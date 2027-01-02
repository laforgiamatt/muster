# Optional profile service

This service runs one Node 24 process with one MongoDB client. The default Muster deployment uses D1 until the profile host is configured. No MongoDB account is needed to play.

## Test locally

Use an isolated disposable MongoDB instance. The test creates random sample records and a TTL index in the muster database.

```sh
cd services/users
npm ci
docker run --rm -d --name muster-test -p 127.0.0.1:27018:27017 mongo:8.0
TEST_URI=mongodb://127.0.0.1:27018 npm test
docker stop muster-test
```

## Operator setup

1. Create a dedicated Atlas project and free cluster if available. Choose a nearby region. Create a database user restricted to readWrite on muster. Keep database credentials in the host secret store.
2. Create one free Render web service from the repository with the Blueprint path services/users/render.yaml. Restrict Atlas network access to the service’s listed outbound addresses. Avoid broad public access. Free hosting can sleep and cause delayed requests.
3. Set MONGODB_URI to the Atlas SRV URI with credentials and TLS. Set PROFILE_KEY to a random 32-byte lowercase hex value from a password manager. Never publish either value. A healthy service returns HTTP 200 on /health after connecting.
4. Configure the passkey host with PROFILE_URL set to the HTTPS onrender.com origin without a trailing slash and the same secret PROFILE_KEY. Leave both unset until activation is approved. Only the Node host receives the database URI.
5. Test a new passkey account across two windows before onboarding users. Verify rename notices, conflict handling, logout and deletion. Never point production at a temporary test database.

The authenticated profile host supplies a pseudonymous account ID and initial display name on first access. MongoDB then holds the active name and revision. D1 retains the original name and handles authentication, groups, scores, collections and honours. Plan a name export and reconciliation before disabling the service. An outage after activation can prevent profile reads and deletion until the host recovers.

Socket.IO sends a revision notice to the same account’s open tabs. A ticket lasts 60 seconds and works once. Notices stop after 15 minutes or a disconnect. Reload to reconnect. Tickets and rooms are process-local, so keep one instance. Erasure replaces the name with a temporary deletion marker that expires after one hour. Passkey keys and session cookies never go to the Node service.
