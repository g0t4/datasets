GG nvim harness + inkling-2-mini follow up to make lua test runner function handle test failure and not die

BTW I should've selected SUT `def test_nvim_headless(test_path): ...` so the model could see return values and not have to assume, that's on me... in this case the test_nvim_headless returned None in the happy path but the model here had ZERO way to tell that! This was good advice from the model!
- this is a hairy area too when it comes to exit codes and mixing Shell Mode with Python Mode in xonsh (and just shells in general)
