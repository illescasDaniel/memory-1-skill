# Evaluation

## Recheck for 1.5.1 (shorter SKILL.md): 9 December 2026

1.5.1 moved the topic-page format and the session-archive details (arguments, limits and errors) into
`references/topic-pages.md` and `references/session-archive.md`, which SKILL.md links. It also tightened the rest of
SKILL.md and shortened the description, from 830 to 618 characters. SKILL.md went from 26,757 to 19,877 characters,
which is about 4,970 estimated tokens, under the checker's 5,000.

SkillEvaluator 0.9.0's keyless quality check gave **A, 96.5/100**: correctness 90, discoverability 100, reliability
100 and efficiency 100. The only remaining note is the generic `run_script()` one.

1.5.2 changed only the description's wording (`: ` became `, namely`, 625 characters), because the 1.5.1 frontmatter was not valid YAML and `npx skills` skipped the skill; the score was not rerun.

The standalone SkillSpector 2.13.3 scan (`--no-llm`) reported **9/100, low severity, recommendation caution**. It had
one finding, the `subprocess` call: fixed, read-only `git` commands, as reviewed before. The "no declared tool scope"
and "session persistence" findings from 1.5.0 no longer fire.

## Recheck for 1.5.0 (friction log): 9 December 2026

On the 1.5.0 skill files (the `friction/` log), SkillEvaluator 0.9.0's keyless quality check gave **A, 91.2/100**:
correctness 85, discoverability 95, reliability 100 and efficiency 85. The 1.4.0 files score the same 91.2 in the
same run, so adding the friction log did not change the score. The 2.3-point drop from the 93.5 below happened
between `a141c5a` and 1.4.0, which added the `NOW.md` and `LATER.md` rules. Efficiency went from 100 to 85 because
SKILL.md grew past the checker's 5,000-token estimate: about 5,600 tokens at 1.4.0 and 6,700 at 1.5.0. The other
quality notes are the generic ones listed below.

`tier1 --no-llm` passed 10 checks, with one not applicable (dependency audit). The embedded SkillSpector scan did not
complete: it "did not return valid JSON", even with `UV_PYTHON=3.13`. The same SkillSpector 2.13.3 wheel, run
standalone with `--no-llm`, reported **22/100, medium risk / caution**. It found the same 3 findings as before: no
declared tool scope, session persistence (by design), and a `subprocess` call (fixed, read-only `git` commands). No
LLM rubric, Tier 2 or Tier 3 was run.

## Independent recheck: 17 November 2026

At skill revision `a141c5a`, SkillEvaluator 0.9.0's keyless quality check reproduced **A, 93.5/100**: correctness 85, discoverability 95, reliability 100 and efficiency 100. These are static heuristics, not a measurement of agent performance. Tier 1 passed 11 applicable checks, with one not applicable, using SkillSpector 2.13.3 on Python 3.13. The standalone keyless security scan reported **medium risk / caution** (22); analysis was partial. The prior LLM-reviewed results below are from an earlier revision and are not directly comparable.

Tier 3 was attempted previously: the docs-1 starter ran against an empty workspace and is not a meaningful evaluation; the full docs-1 run hit exhausted API credit, and the memory-1 run stopped before attempts. Neither produced a valid result. The earlier LLM rubric and review used OpenAI models and were not rerun in this keyless recheck.

The original checks on 2026-11-17 used [NVIDIA SkillEvaluator](https://github.com/NVIDIA/SkillEvaluator) 0.9.0. Its initial SkillSpector launch failed on the local Python setup; a standalone scan was used. The independent recheck above used a Python 3.13 SkillSpector 2.13.3 installation and completed the embedded scan.

| Check | Result |
| --- | --- |
| Quality score | A, 93.5/100 (correctness 85, discoverability 95, reliability 100, efficiency 100); was B, 86.0 before the Purpose, Examples, Limitations and Troubleshooting sections |
| LLM rubric score (previous revision) | 85.5/100 |
| Tier 1 (schema, version, license, code risk, lint, unicode) | Independent recheck: 11 applicable checks passed, none failed; one dependency audit not applicable. The embedded security scan passed using the Python 3.13 workaround. |
| Tier 2 (duplicate context, previous revision) | passed, no duplicated content found |
| PII and secrets scans | passed |
| SkillSpector (with LLM review, previous revision) | risk score 37, MEDIUM, recommendation CAUTION; 3 findings confirmed (no declared permissions, broad trigger description, cross-session state), 1 disagreed (subprocess call) |

The confirmed SkillSpector findings are accepted: a memory skill persists notes across sessions by design, it reads and writes files in the project and, only when the user asks for it, reads local transcript stores and runs a local script. The `subprocess` finding was reviewed and rejected (it runs only fixed, read-only `git` commands with no shell).

The latest revision was re-checked with the keyless checks only (quality score, Tier 1 without the LLM rubric, and
SkillSpector without its LLM review, which reported the same findings as before); rows marked "previous revision" come
from the revision before it.

No valid result is available from Tier 3, the live agent evaluation (with-skill vs. without-skill runs of a coding agent; it works with
rootless Podman through the Docker CLI, but needs paid model credit). The remaining quality notes are generic ones that
do not fit this skill: a long description that carries the trigger conditions, a `version` field that is set under
`metadata:` rather than at the top level (the Agent Skills spec has no top-level `version`), and `run_script()` examples,
which belong to another agent harness.

Reproduce:

```bash
uvx --python 3.13 --from 'skillevaluator[all]==0.9.0' skillevaluator quality-check ./skills/memory-1
```

## Project benchmark

See [benchmark.md](benchmark.md) for the full setup, results and limitations.
