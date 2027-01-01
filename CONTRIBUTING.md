# Contributing

Bug reports and install reports are welcome, especially from hardware other than an AMD GPU on Ubuntu 24.04.

**Reporting a problem:** open an issue with your distribution, GPU, install command and the output of
`sudo aibox status` and `sudo aibox logs <service>`. Remove your access token and any API keys first.
Security problems go through [SECURITY.md](SECURITY.md), not a public issue.

**Sending a change:**

1. Keep each pull request to one fix or feature, and say how you tested it.
2. Run the quick checks:
   ```bash
   bash -n install.sh uninstall.sh
   python3 -m unittest discover -s tests
   (cd modelbench && python3 -m unittest test_coding_harness)
   ```
3. If you touched the installer, a service or access control, also run the install test from the README's
   Testing section.
4. Anything that needs root goes through `lib/aibox-priv` with its own checks, never a wider sudo rule.

Changes are accepted under the MIT licence of this repository.
