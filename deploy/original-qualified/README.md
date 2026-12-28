# Disabled release qualification draft

No workflow, source export, secret, build, signing, GitHub release, or Oracle action is enabled by this branch.

The public Builder policy is unchanged: source and production signing keys stay private. The existing Oracle service already consumes approved **private** repository draft releases with tag `v<version>-portgamehub` and two exact assets `port-game-hub-<code>.apk` and `.apk.sha256`. It verifies the original APK signer and Android identity, checks version monotonicity, backs up the live APK/manifest, and changes the existing official channel atomically.

For the next authorized modification:

1. Establish GitHub billing/quota so private build/sign cannot incur an unapproved cost. If unavailable, do not run. A free public builder would need an independently approved private-source transport architecture and policy change; this branch does not authorize either.
2. Review the actual private source/engine merge and pin the exact private commit; protect the trusted workflow and add owner-only/main-only/no-bypass original signing and draft-publish gates before exposing credentials. Existing repository secrets must not be exported. Separate unsigned build from signing on a fresh trusted runner; validate exact reviewed build provenance and bytes before original-key signing.
3. Review explicit next release intent on protected main: exact predecessor, monotonic version code/name, exact reviewed source commit. Replace hardcoded 1.0.4 in the existing combined build with only validated version fields. Keep intent disabled until all live controls are checked.
4. On a protected single-run entry point, verify the reviewed source locally and provide its verified commit as `REVIEWED_SOURCE_SHA`, verify exact live OTA manifest and signed APK using the qualification guard. The guard creates a new checksum sidecar and prints LOCAL_ONLY; it performs no release or network action.
5. Use a separate protected publish step. Confirm no existing conflicting tag/draft/asset and exact original signature and signed hash again; create the exact private draft with both named assets, not a public release. Re-read the exact private draft/asset digest before reporting. Existing Oracle timer can then apply the candidate using its current guarded mechanism. Never retry publication or signing after ambiguous failure; inspect existing state first.
6. Read back exact official manifest and stream hash of the package; user receives the update inside the app. Phone installation and actual game compatibility are distinct and require real phone testing.

This is local qualification code plus a disabled intent, not a live or independently verified production pipeline. Existing stable release is untouched.

Offline: `python3 -B -m unittest -v test_qualify.py` (six test cases; no device or signing tests).
