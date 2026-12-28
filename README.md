# Port Game Hub Builder

Policy proposal for the owner's public-only build location. Android product source remains private in its existing preservation repository. No private Actions build and no Oracle build.

The public builder may eventually run two isolated modes on standard GitHub-hosted public runners:

- **Upstream open-source-only engine QA:** exact reviewed public source and toolchain, no private app checkout, no credential, no production signer. No engine workflow is active yet.
- **Private app ephemeral build:** denied by default. Separate exact owner-authorized, protected, non-public-source transport qualification is required before enabling. Public plaintext source export remains prohibited.

The public repository must never contain private source, private logs/diagnostic files, credentials, or production signing keys. Private artifact plaintext must never be exposed in public artifacts or logs. Build output for the private app leaves its ephemeral build only under approved encryption to the existing private signer/publisher; production key stays in its existing protected store. Oracle is only an existing protected non-build transfer/signing/OTA service where authorized.

Current production OTA stays unchanged. Candidate templates ending in .disabled are not GitHub workflows. This branch is not main and no build/dispatch is authorized by this proposal.
