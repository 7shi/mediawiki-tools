-- A minimal stand-in for the MediaWiki/Scribunto environment, enough to run wiki Lua modules
-- (Module:...) outside MediaWiki. Loaded by mediawiki_tools.scribunto into a lupa LuaRuntime (Lua 5.1).
--
-- This file is written from the documented Scribunto API; it contains no Scribunto or wiki code.
-- The chunk returns a function that takes a config table and returns the API table:
--   cfg.lualib      Scribunto's lualib directory (with a trailing /); mw.ustring, mw.text and mw.uri
--                   are loaded from there
--   cfg.source      function(name) -> source of Module:<name>, or nil if the module does not exist
--   cfg.namespaces  {id = name} of the wiki (siteinfo of the dump)
--   cfg.lang        language code of the wiki (mw.getContentLanguage():getCode())
--   cfg.per_page    module names to reload when the current page changes (they read the page name at load time)
-- mw.* only covers what the modules in use need; extend it when a module needs more.

return function(cfg)
	local lualib = cfg.lualib
	package.path = lualib .. "?.lua;" .. package.path

	-- require("Module:foo/bar") gets its source from cfg.source. Like package.loaders[2] in Scribunto,
	-- a missing module gives nil (Module:load and others use it to test for existence).
	local function module_loader(name)
		local m = name:match("^Module:(.+)$")
		if not m then return nil end
		local src = cfg.source(m)
		if src == nil then return nil end
		return assert(loadstring(src, "@" .. name))
	end
	table.insert(package.loaders, 2, module_loader)

	mw = {}
	mw.ustring = require("ustring/ustring")

	-- PHP side of mw.text: no strip markers occur here, so they are returned unchanged
	local function same(s) return s end
	mw_interface = { unstrip = same, unstripNoWiki = same, killMarkers = same }
	dofile(lualib .. "mw.text.lua").setupInterface({})  -- require would turn "." into "/"

	-- PHP side of mw.uri: anchors only replace spaces with "_"; URLs are relative paths
	mw_interface = {
		anchorEncode = function(s) return (s:gsub(" ", "_")) end,
		localUrl = function(page) return "/wiki/" .. page end,
		fullUrl = function(page) return "/wiki/" .. page end,
		canonicalUrl = function(page) return "/wiki/" .. page end,
	}
	dofile(lualib .. "mw.uri.lua").setupInterface({ defaultUrl = "/" })
	mw_interface = nil

	-- mw.language: MediaWiki's language data is not available, so this is a shape check only
	mw.language = {
		isKnownLanguageTag = function(code)
			return type(code) == "string" and code:match("^%l%l%l?[%l%d%-]*$") ~= nil
		end,
	}
	-- The content language has only case functions, without language-specific rules
	local content_language = {
		getCode = function() return cfg.lang end,
		lc = function(_, s) return mw.ustring.lower(s) end,
		uc = function(_, s) return mw.ustring.upper(s) end,
		lcfirst = function(_, s) return mw.ustring.lower(mw.ustring.sub(s, 1, 1)) .. mw.ustring.sub(s, 2) end,
		ucfirst = function(_, s) return mw.ustring.upper(mw.ustring.sub(s, 1, 1)) .. mw.ustring.sub(s, 2) end,
	}
	function mw.language.getContentLanguage() return content_language end
	mw.getContentLanguage = mw.language.getContentLanguage

	-- mw.site.namespaces from the dump's siteinfo: keyed by id (for pairs), also indexed by name
	local namespaces, ns_by_name = {}, {}
	for id, name in pairs(cfg.namespaces) do
		local ns = { id = id, name = name, canonicalName = name, isSubject = id >= 0 and id % 2 == 0,
		             isTalk = id > 0 and id % 2 == 1, isContent = id == 0 }
		namespaces[id] = ns
		ns_by_name[name] = ns
	end
	mw.site = { namespaces = setmetatable(namespaces, { __index = ns_by_name }) }

	local data_cache = {}
	function mw.loadData(name)
		if data_cache[name] == nil then data_cache[name] = require(name) end
		return data_cache[name]
	end

	-- Title objects. The namespace prefix is resolved with the wiki's namespaces; pages have no
	-- content here (getContent returns nil) and are assumed to exist.
	local title = ""
	local title_mt = {}
	local function title_equals(a, b) return a.fullText == b.fullText end
	title_mt.__eq = title_equals
	local function make_title(full, ns_hint)
		if type(full) == "table" then return full end
		local ns, text = 0, full
		local prefix, rest = full:match("^([^:]+):(.+)$")
		if prefix and ns_by_name[prefix] then
			ns, text = ns_by_name[prefix].id, rest
		elseif type(ns_hint) == "number" then
			ns = ns_hint
		elseif type(ns_hint) == "string" and ns_by_name[ns_hint] then
			ns = ns_by_name[ns_hint].id
		end
		local nsText = namespaces[ns] and namespaces[ns].name or ""
		local fullText = nsText == "" and text or nsText .. ":" .. text
		local root, base, sub = text, text, text
		if ns ~= 0 and text:find("/") then
			root = text:match("^([^/]*)")
			base = text:match("^(.*)/")
			sub = text:match("([^/]*)$")
		end
		return setmetatable({
			text = text, nsText = nsText, namespace = ns, fullText = fullText, prefixedText = fullText,
			subpageText = sub, baseText = base, rootText = root,
			interwiki = "", fragment = "", isContentPage = ns == 0, isExternal = false, isLocal = true,
			isRedirect = false, exists = true,
			getContent = function() return nil end,
		}, title_mt)
	end
	mw.title = {
		getCurrentTitle = function() return make_title(title) end,
		new = function(text, ns) return make_title(text, ns) end,
		makeTitle = function(ns, text) return make_title(text, ns) end,
		equals = title_equals,  -- Module:pages tells title objects apart by this __eq
	}

	-- The frame of {{#invoke:}}. Only the parent (template call) arguments are available; parser
	-- functions and templates cannot be expanded, so they give "", and preprocess returns its input.
	local frame_methods = {
		callParserFunction = function() return "" end,
		expandTemplate = function() return "" end,
		extensionTag = function() return "" end,
		preprocess = function(self, text) return type(text) == "table" and text.text or text end,
	}
	frame_methods.__index = frame_methods
	-- The template that made the call is unknown; its title is given as the current page.
	local function make_frame(module, args, parent_args)
		local parent = setmetatable({ args = parent_args }, frame_methods)
		function parent:getTitle() return title end
		local frame = setmetatable({ args = args }, frame_methods)
		function frame:getParent() return parent end
		function frame:getTitle() return "Module:" .. module end
		return frame
	end
	local current_frame = make_frame("", {}, {})
	function mw.getCurrentFrame() return current_frame end

	local function set_title(t)
		if t == title then return end
		title = t
		for _, name in ipairs(cfg.per_page) do package.loaded[name] = nil; data_cache[name] = nil end
	end

	local function get(module, func)
		local f = require("Module:" .. module)[func]
		if not f then error("no function " .. func .. " in Module:" .. module) end
		return f
	end

	local function copy(t)
		local r = {}
		for k, v in pairs(t or {}) do r[k] = v end
		return r
	end

	local api = {}
	-- require("Module:<module>")[func](...)
	function api.call(module, func, ...)
		return get(module, func)(...)
	end
	-- {{#invoke:<module>|<func>|args...}} on page t, called from a template with parent_args
	function api.invoke(module, func, t, args, parent_args)
		set_title(t)
		current_frame = make_frame(module, copy(args), copy(parent_args))
		return get(module, func)(current_frame)
	end
	return api
end
