# Ralph Loop

This context defines the work and review concepts used by the Rambling Penguin Loop.

## Work and review

**Ticket**:
A tracker item describing a bounded piece of user-visible or maintenance work.

**Layer**:
A complete, reviewable unit of change represented by one branch and one pull request; a ticket may need multiple layers.

**PR stack**:
An ordered chain of dependent pull requests where each layer is based on the layer below it.

**Audit candidate**:
A proposed ticket created from a diagnostic audit and awaiting backlog refinement.

**Review-ready**:
A ticket state meaning all of its implementation layers are open and required checks are green; it is not done until merged.

**Uncertain work**:
Work whose scope, impact, or verification cannot be established confidently from available evidence.
