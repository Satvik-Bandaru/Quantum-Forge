# Optional Amazon Braket access

Everything local runs without this adapter. Live access is **unverified**. Mock tests exercise the SDK contract only. Before opting in, verify current pricing, backend access, regional restrictions, IAM permissions and result schema with AWS.

1. On a trusted local computer install `python -m pip install "boto3>=1.35,<2"` in the project virtual environment. Use an AWS profile or temporary credentials outside this project. Use least privilege. Never enter secrets into Quantum Forge.
2. Set `AWS_PROFILE`, `QF_BRAKET_REGION` and `QF_BRAKET=1` in the server environment. Set `QF_BRAKET_BUCKET` to a private results bucket in the same region. Restart the local production launcher. Access uses the normal SDK credential chain, including automatic request signing.
3. In Advanced Labs open External hardware. Discover and inspect a device. An ONLINE response does not guarantee eligibility, supported operations or immediate availability. Discovery is limited to 500 devices.
4. **Paid access** also requires `QF_BRAKET_SUBMIT=1`. Leave it unset unless intentionally authorizing paid tasks on this computer. The submission dialog shows shots and device. Each approval submits one two-qubit OpenQASM Bell circuit. Submission can incur task, shot and storage costs. There is no automatic resubmission. On timeout inspect the provider console before trying again.
5. Keep the task ARN privately. Use Check task and compare to refresh status and retrieve completed measurement lists from the configured bucket and prefix. Only matching source, task ID, shot count and binary pairs are accepted. Results are compared with the ideal local statevector by total variation distance. Matching populations alone do not establish entanglement.

The adapter uses same-origin POST with a custom header and avoids recording credentials, raw provider errors or task IDs in local history. It requires a trusted single-user machine. Never expose the server publicly. Other processes running as your user can access the same SDK profile. Disable provider access after use.
