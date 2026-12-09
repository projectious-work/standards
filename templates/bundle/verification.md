# Verification

## Purpose and scope

This standard defines how a change shows that it works before it is merged or released.

## Principles

- **VER-001** A change is verified in the layers {{decide: test layers and what each proves}}; the specification chain of `SPC-001` names the steps whose output a test checks.

## Rules

- **VER-002** Before a change leaves the developer's machine, the local gate {{decide: local gate commands}} passes.

## Verification

- **VER-003** A pull request shows its proof: {{decide: what a pull request must show}}.

## Agent briefing

> Verify every change in the layers the standard names.
> Run the local gate before pushing.
> Show the proof in the pull request.
