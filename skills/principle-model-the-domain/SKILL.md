---
name: principle-model-the-domain
description: "Apply when designing types, writing stateful logic, or when code branches a lot or repeats a shape assumption across files."
user-invocable: false
disable-model-invocation: true
---

# Model the Domain

Encode the domain in a data structure instead of scattering it across conditionals. The right structure makes invalid states unrepresentable and deletes branches.

Reach for a state machine instead of scattered booleans or phase checks, a typed model instead of loose parameters, a map, registry, or discriminated union instead of branching spread across files, a reducer instead of ad hoc mutations, and an index, queue, or normalized collection where the access pattern calls for it.

- **Brand semantic primitives.** If two arguments share a primitive type but mean different things, give each its own type and validate once at creation.
- **Derive types from authoritative schemas.** When a schema file owns a shape, derive the type from it instead of hand-rolling a parallel one.
- **Do not force it.** Keep boring code when the shape is clear, local, and unlikely to grow, and distrust an abstraction that adds indirection without removing branches or invalid states.
- **Name it in the project's words.** When the repository or app has a `GLOSSARY.md`, name types, modules, and functions with its terms and avoid the synonyms it rejects.

The sign that you skipped this: a feature that grows an if/else chain by one more branch, or a second boolean that must stay in sync with the first. For TypeScript syntax, see the **typescript-best-practices** skill.
