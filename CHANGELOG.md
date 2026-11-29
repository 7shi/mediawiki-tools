# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `mediawiki_tools.wiktionary`: English Wiktionary helpers
  - `page`: `Wiktionary` (page access following redirects) and `section()`
  - `templates`: flat and nested template parsing, argument helpers, etymology template families
  - `langs`: `Languages`, language codes and headings read from `Module:languages` / `Module:etymology languages`
  - `etymology`: etymology sections and `Resolver` (`get`, `lemma`, `ancestors`, `reach`)
- `collect-lang --etymology`: keep only Etymology sections (`<Language>.etymology.txt`)
- `search-title TERM... [-l LANGUAGE]`: title search ignoring diacritics, case, `·` and hyphens
