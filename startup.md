The default credentials are set by the bootstrap script:
Username: admin@inventa.com
Password: change-me
If you haven't run the bootstrap yet, start the demo tenant first:
python -m api.scripts.bootstrap
Then open http://localhost:3000/login and sign in with those credentials.
You can change them when bootstrapping:
python -m api.scripts.bootstrap --email you@company.com --password YourPass123