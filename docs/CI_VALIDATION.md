# CI validation

The initial CI workflow run exposed that the runner did not check out the repository before running npm scripts. The workflow was corrected to fetch the exact triggering commit using Git directly, with read-only repository permissions and no third-party action dependency. The next run must pass syntax checks and the policy-engine unit suite before this component is considered CI-verified.
