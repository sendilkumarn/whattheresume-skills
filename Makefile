# One command that runs every validator this plugin is held to.
#
#   make check     everything below, in order
#   make sync      regenerate the per-harness rules copies
#   make help      what each target does
#
# Gating (fails the build):
#   scripts/check_plugin.py        manifests, skills, commands, rules copies
#   scripts/sync_rules.py --check  a generated rules copy is stale
#   scripts/make_pdf_fixture.py --check  the committed PDF fixture is stale
#   agy plugin validate            Antigravity — only when `agy` is installed
#   agy plugin install             a clean export installs — when `agy` is installed
#   gemini extensions validate     Gemini CLI — only when `gemini` is installed
#
# Advisory (prints, never fails):
#   validate_skill.cjs             lives inside a version-pinned Gemini CLI
#                                  bundle, so a non-zero exit can mean the path
#                                  moved rather than a skill being wrong
#   gh skill publish --dry-run     needs gh >= 2.90 and an authenticated
#                                  account, so a failure can be auth, not spec
#
# A missing external tool is a skip, never a failure: CI must not break because
# a machine has no Antigravity CLI.

SHELL := /bin/sh
ROOT := $(CURDIR)
PYTHON ?= python3

SKILL_DIRS := $(wildcard $(ROOT)/skills/*/.)

.PHONY: check sync help check-manifests check-rules check-antigravity \
        check-gemini check-skill-spec check-agent-skills check-scripts check-evals \
        check-install

check: check-manifests check-rules check-scripts check-evals check-antigravity check-gemini \
       check-install check-skill-spec check-agent-skills
	@echo
	@echo "make check: all gating validators passed."

## check-manifests: manifests, skills, commands, symlinks (gating)
check-manifests:
	@echo "==> check_plugin.py (gating)"
	@$(PYTHON) -I scripts/check_plugin.py

## check-rules: the generated rules copies match their source (gating)
check-rules:
	@echo
	@echo "==> sync_rules.py --check (gating)"
	@$(PYTHON) -I scripts/sync_rules.py --check

## check-scripts: extraction, quote and packaging regressions (gating)
check-scripts:
	@echo
	@echo "==> resume and packaging regressions (gating)"
	@$(PYTHON) -I scripts/test_resume_scripts.py

## check-evals: scenario fixtures and evaluation-runner regressions (offline, gating)
check-evals:
	@echo
	@echo "==> evaluation harness regressions (offline, gating)"
	@$(PYTHON) -I scripts/test_evals.py
	@$(PYTHON) -I scripts/make_pdf_fixture.py --check

## check-antigravity: agy plugin validate (gating when installed)
check-antigravity:
	@echo
	@echo "==> agy plugin validate (gating when installed)"
	@if command -v agy >/dev/null 2>&1; then \
		agy plugin validate "$(ROOT)"; \
	else \
		echo "   skipped: agy not on PATH (Antigravity CLI)"; \
	fi

## check-gemini: gemini extensions validate (gating when installed)
check-gemini:
	@echo
	@echo "==> gemini extensions validate (gating when installed)"
	@if command -v gemini >/dev/null 2>&1; then \
		gemini extensions validate "$(ROOT)"; \
	else \
		echo "   skipped: gemini not on PATH (Gemini CLI)"; \
	fi

## check-install: a fresh install from a clean export actually loads (gating when installed)
#
# `agy plugin install` copies the directory it is given, so installing the
# working tree would ship whatever is lying in it. A `git archive` export is
# what someone who clones actually gets, symlinks included, so that is what is
# installed here. Antigravity's CLI is not on a public package registry, so
# this cannot run in CI the way the Gemini, Codex and Claude Code jobs do.
check-install:
	@echo
	@echo "==> fresh install from a clean export (gating when installed)"
	@if ! command -v agy >/dev/null 2>&1; then \
		echo "   skipped: agy not on PATH (Antigravity CLI)"; \
	elif ! git -C "$(ROOT)" rev-parse --git-dir >/dev/null 2>&1; then \
		echo "   skipped: not a git checkout, so there is nothing to export"; \
	else \
		tmp=`mktemp -d`; \
		trap 'rm -rf "$$tmp"' EXIT INT TERM; \
		mkdir -p "$$tmp/export" "$$tmp/home"; \
		git -C "$(ROOT)" archive HEAD | tar -x -C "$$tmp/export"; \
		HOME="$$tmp/home" agy plugin install "$$tmp/export" >"$$tmp/install.log" 2>&1 || \
			{ cat "$$tmp/install.log"; exit 1; }; \
		listed=`HOME="$$tmp/home" agy plugin list 2>&1`; \
		echo "$$listed" | grep -q 'whattheresume' || \
			{ echo "   the installed plugin is not listed:"; echo "$$listed"; exit 1; }; \
		echo "$$listed" | grep -q '5 skills' || \
			{ echo "   expected 5 skills:"; echo "$$listed"; exit 1; }; \
		for skill in resume-review ats-tailor cover-letter interview-prep linkedin-profile; do \
			test -f "$$tmp/home/.gemini/config/plugins/whattheresume/skills/$$skill/SKILL.md" || \
				{ echo "   missing installed skill: $$skill"; exit 1; }; \
		done; \
		python3 -I "$$tmp/home/.gemini/config/plugins/whattheresume/skills/resume-review/scripts/extract_resume.py" \
			"$(ROOT)/examples/sample-resume.txt" >/dev/null 2>&1 || exit 1; \
		echo "   agy: 5 skills installed from a clean export and the helper runs"; \
	fi

## check-skill-spec: Gemini CLI's own per-skill validator (advisory)
check-skill-spec:
	@echo
	@echo "==> validate_skill.cjs, per skill (advisory)"
	@validator=''; \
	if command -v gemini >/dev/null 2>&1 && command -v node >/dev/null 2>&1; then \
		entry=`readlink -f "\`command -v gemini\`" 2>/dev/null || true`; \
		case "$$entry" in \
			*/bundle/*) pkg=$${entry%/bundle/*}; \
				cand="$$pkg/bundle/builtin/skill-creator/scripts/validate_skill.cjs"; \
				[ -f "$$cand" ] && validator="$$cand" ;; \
		esac; \
	fi; \
	if [ -z "$$validator" ]; then \
		echo "   skipped: validate_skill.cjs not found in the Gemini CLI bundle"; \
	else \
		for dir in $(SKILL_DIRS); do \
			printf '   %s: ' "`basename \"\`dirname \"$$dir\"\`\"`"; \
			node "$$validator" "$$dir" || echo "   (advisory only)"; \
		done; \
	fi

## check-agent-skills: GitHub's Agent Skills spec check (advisory)
check-agent-skills:
	@echo
	@echo "==> gh skill publish --dry-run (advisory)"
	@if command -v gh >/dev/null 2>&1 && gh skill --help >/dev/null 2>&1; then \
		for dir in $(SKILL_DIRS); do \
			gh skill publish "$$dir" --dry-run || echo "   (advisory only)"; \
		done; \
	else \
		echo "   skipped: gh not on PATH, or too old for \`gh skill\` (needs >= 2.90)"; \
	fi

## sync: regenerate the per-harness rules copies from shared/skill-rules.md
sync:
	@$(PYTHON) -I scripts/sync_rules.py

## help: list the targets
help:
	@grep -E '^## ' $(firstword $(MAKEFILE_LIST)) | sed 's/^## /  /'
