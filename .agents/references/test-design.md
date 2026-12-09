# Test Design

Follow applicable repository requirements for coverage and test conventions. Apply these design rules to the behaviors in scope.

- Give each case one independently failing behavior. Split outcomes that can regress independently, even when they share setup. Keep assertions together when they establish one outcome, such as reporting a rejection and leaving data unchanged. Use named parameterized cases for representative inputs that exercise the same behavior.
- Use the lowest test layer that can exercise the behavior through the supported interface of the code that owns it. Use a higher layer only when the case needs a capability the lower layer lacks, such as native keyboard behavior, real layout, or wiring across components. Count existing coverage when it exercises the same condition and would catch the same regression.
- Choose inputs and assertions that would catch a plausible regression. For example, to detect scaling from a rounded display value, use a sequence where recalculating from the original amount and scaling the rounded amount produce different results.
