# Muster Local • 3.4.2

This optional edition hosts both the player page and the builder on your computer. It requires Docker Desktop with Linux containers and an internet connection for the first build and some builder resources. Leave Docker running during play. Use one mode at a time.

## Use your Atlas Free database

1. In MongoDB Atlas, open the desired project and choose **Database → Clusters**. Reuse a free cluster or choose **Create → Free (M0)** and name it **Muster**. Check that the price is $0 before creating. Skip paid upgrades, sample data and extras.
2. Under **Database Access**, create a database user with a unique generated password. Grant **readWrite** on the **muster** database only. Select the Muster cluster if the interface offers a cluster restriction. This user is separate from your Atlas website login.
3. Under **Network Access**, add only the current public IP address of the computer running the app. Keep the list narrow. Update it if your home IP changes.
4. Use **Connect → Drivers → Node.js** to copy the SRV connection string. Replace the password placeholder locally. Percent-encode special characters in credentials. Keep the connection string private.
5. In the extracted folder, create a plain text file named **atlas.env**. Put one line in it using your actual connection string in place of the example. Keep the query options from Atlas.

       MONGODB_URI=mongodb+srv://USER:PASSWORD@CLUSTER.mongodb.net/?retryWrites=true&w=majority

6. From that folder, run the following commands in Terminal or PowerShell.

       docker compose -f atlas.yaml up -d --build
       docker compose -f atlas.yaml logs app

7. When the log shows **Muster Local is ready**, open http://localhost:8787 and choose **Sign in → Create profile**. Use localhost exactly. In Atlas, check **Browse Collections → muster → users** for the new record. Open the profile in a second tab and rename the first one to check for a change notice.

To stop the Atlas edition, run `docker compose -f atlas.yaml down`. To relaunch, use `docker compose -f atlas.yaml up -d`. Docker administrators on this computer can read the database secret. Keep atlas.env private and never redistribute your configured folder.

## Try it without Atlas

Run `docker compose up -d --build`, then open http://localhost:8787. This starts a separate, private MongoDB container. To stop, run `docker compose down`. Each edition has separate storage. Avoid deleting Docker volumes. Switching editions does not transfer existing users.

## What is stored

MongoDB stores a pseudonymous ID, current display name, revision and timestamps. The local SQLite volume holds passkey registrations, sessions, initial names, group data, collections, honours and games. Back up both stores. The public version of Muster remains separate. No existing friends, accounts or invite codes are imported. Only the local computer can reach this app. Avoid port forwarding.

Socket.IO notifies other open profile tabs about display name changes. Reload after a notice to see the new name. Connections time out after 15 minutes. Reopen Group models to get newer counts. Usage reporting is disabled in the local build.
