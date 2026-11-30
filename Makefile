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
        check-gemini check-skill-spec check-agent-skills check-scripts check-evals

check: check-manifests check-rules check-scripts check-evals check-antigravity check-gemini \
       check-skill-spec check-agent-skills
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
