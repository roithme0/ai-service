# Test Design

Follow applicable repository requirements for coverage and test conventions.

## Coverage and maintenance

- **Coverage.** Add or adapt tests where they provide meaningful regression protection. Count existing tests that exercise the same condition and would catch the same regression.
- **Test removal.** Follow repository rules and explain each removal. Remove tests that are redundant, obsolete, flaky, or prevent legitimate refactoring only when the change preserves relevant regression coverage.

## Choosing the test layer and suite

- **Test layer.** Use the lowest layer that can exercise the behavior through the supported interface of the code that owns it. Move up a layer only when the test needs a capability such as wiring across components.
- **Placement.** Follow repository conventions and place the test with the component whose behavior the assertions verify. Setup and triggers may come from other components. For a workflow that spans components, use the suite where the repository keeps coverage of that workflow.
- **Browser.** Use a real browser when correctness depends on layout or native browser interactions.
- **End-to-end tests.** Add end-to-end tests only when explicitly requested. Maintain existing end-to-end coverage as needed.

## Designing test cases

- **Case boundaries.** Split behaviors that can regress independently, even when they share setup or expected values. Check whether each operation, failure mode, or interface has its own contract to verify. Keep actions and assertions together when they establish one outcome, such as returning a rejection and leaving data unchanged. Test multiple actions or paths together when their sequence, interaction, or agreement is part of the contract.
- **Shared setup and inputs.** Reuse fixtures and expected values when they represent the same setup or expectation and each case remains easy to read. Use named parameterized cases for representative inputs that exercise the same behavior.
- **Assertions.** Exercise the behavior through its supported interface. Choose inputs and assertions that would catch a plausible regression, and derive expected results independently of the production logic being tested. For example, to detect scaling from a rounded display value, choose inputs for which scaling the rounded amount and recalculating from the original amount produce different results.
