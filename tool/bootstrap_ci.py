"""Generate public demo configuration only in CI; never replace real files."""
import argparse
import json
import os
import plistlib
from pathlib import Path

if os.environ.get("CI") != "true":
    raise SystemExit("This script is only for CI demo configuration.")
parser = argparse.ArgumentParser()
parser.add_argument("--ios", action="store_true", help="Generate iOS instead of Android demo files")
ios = parser.parse_args().ios
app_id = "1:123456789:ios:abcdef123456" if ios else "1:123456789:android:abcdef123456"
options = Path("lib/firebase_options.dart")
if not options.exists():
    options.write_text(f"""import 'package:firebase_core/firebase_core.dart';
class DefaultFirebaseOptions {{
  static const currentPlatform = FirebaseOptions(
    apiKey: 'demo-healthpal-ci-public-placeholder',
    appId: '{app_id}',
    messagingSenderId: '123456789', projectId: 'demo-healthpal',
  );
}}
""")
if ios:
    config = Path("ios/Runner/GoogleService-Info.plist")
    if not config.exists():
        config.parent.mkdir(parents=True, exist_ok=True)
        with config.open("xb") as output:
            plistlib.dump({
                "API_KEY": "demo-healthpal-ci-public-placeholder",
                "GCM_SENDER_ID": "123456789",
                "GOOGLE_APP_ID": app_id,
                "PROJECT_ID": "demo-healthpal",
                "BUNDLE_ID": "com.yj.healthManagementApp",
                "PLIST_VERSION": "1",
                "IS_ANALYTICS_ENABLED": False,
            }, output)
    raise SystemExit(0)
config = Path("android/app/google-services.json")
if not config.exists():
    config.parent.mkdir(parents=True, exist_ok=True)
    config.write_text(json.dumps({
        "project_info": {"project_number": "123456789", "project_id": "demo-healthpal", "storage_bucket": "demo-healthpal.appspot.com"},
        "client": [{"client_info": {"mobilesdk_app_id": "1:123456789:android:abcdef123456", "android_client_info": {"package_name": "com.example.health_management_app"}}, "api_key": [{"current_key": "demo-healthpal-ci-public-placeholder"}]}],
        "configuration_version": "1",
    }))
