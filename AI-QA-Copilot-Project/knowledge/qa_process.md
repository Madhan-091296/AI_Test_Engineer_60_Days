# QA team process

## Severity definitions
Critical: a core flow is blocked for all users, or data loss, or a security breach, with no workaround. Major: a core flow is broken for some users, or a workaround exists. Minor: a non-core function is wrong. Trivial: cosmetic only.

## Priority definitions
P1: fix before the next release. P2: fix this sprint. P3: fix when possible. Priority is set by the product owner.

## Definition of done
Code reviewed, automated tests written and passing in CI, acceptance criteria met, no open Critical or Major bugs for the story.

## Release exit criteria
All High priority test cases executed, pass rate at least 95%, no open Critical bugs, AI eval gate passed for any prompt or model change.

## Test environments
QA environment for daily testing, staging for release candidates. Supported browsers: Chrome, Firefox and Safari (latest versions) and one Android phone.

## AI usage rules
Use only approved AI tools. Never paste customer data, passwords or keys. Every AI output is reviewed by a person before use. Log prompts and outcomes for AI features.
