#!/usr/bin/env python3
"""Releases the newest version: if Apple has approved it and it's waiting for you
(PENDING_DEVELOPER_RELEASE), it goes live now. Otherwise the version is switched to
release by itself as soon as it's approved."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from appstore_upload import call, rel, BUNDLE_ID

app_id = call("GET", f"/apps?filter[bundleId]={BUNDLE_ID}")["data"][0]["id"]
versions = call("GET", f"/apps/{app_id}/appStoreVersions?filter[platform]=IOS&limit=5")["data"]
v = versions[0]
state = v["attributes"].get("appStoreState") or v["attributes"].get("appVersionState")
print("Version", v["attributes"]["versionString"], state, "release:", v["attributes"].get("releaseType"))
if state == "PENDING_DEVELOPER_RELEASE":
    r = call("POST", "/appStoreVersionReleaseRequests", {"data": {"type": "appStoreVersionReleaseRequests",
             "relationships": {"appStoreVersion": rel("appStoreVersions", v["id"])}}})
    print("✓ Released! It shows up on the App Store within a few hours." if r is not None else "✗ Apple refused the release")
    sys.exit(0 if r is not None else 1)
if v["attributes"].get("releaseType") != "AFTER_APPROVAL":
    r = call("PATCH", f"/appStoreVersions/{v['id']}", {"data": {"type": "appStoreVersions", "id": v["id"],
             "attributes": {"releaseType": "AFTER_APPROVAL"}}})
    print("✓ Will release by itself as soon as Apple approves it." if r is not None else "✗ Couldn't change the release setting")
    sys.exit(0 if r is not None else 1)
print("Already set to release by itself when approved.")
