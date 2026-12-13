# Home care planner on Netlify

This folder is ready to deploy:

```
netlify-site/
  netlify.toml                  build settings (publish = public, functions = netlify/functions)
  package.json                  @anthropic-ai/sdk for the function
  public/index.html             the app
  netlify/functions/plan.mjs    server-side Claude call (keeps your API key out of the browser)
```

## What you need
1. **A Netlify account** (free tier is enough).
2. **An Anthropic API key** from console.anthropic.com, with billing set up. Set a monthly spend limit there. Each plan costs well under one US cent.
3. **This repo connected to Netlify, or the Netlify CLI.**

## Deploy (Git, recommended)
1. Netlify → *Add new site* → *Import an existing project* → GitHub → pick `graduation-nextleap-project`.
2. Branch: `main-ulkdle`. **Base directory: `netlify-site`**. Leave the build command empty. Publish directory and functions directory come from `netlify.toml`.
3. *Site configuration → Environment variables* → add `ANTHROPIC_API_KEY` = your key, scoped to **Functions**.
4. Deploy, then redeploy once after adding the key.
5. *Forms* → enable form detection, so test sessions are saved under **test-session**.

## Deploy (CLI)
```
npm i -g netlify-cli && cd netlify-site && npm install
netlify login && netlify init
netlify env:set ANTHROPIC_API_KEY sk-ant-...
netlify deploy --prod
```

## Check it works
- Open the site → **Plan it with Claude** → the source line under the headline should say "Personalised by Claude…". If it says the quick plan, check the function log in Netlify (*Logs → Functions*).
- **Add reminders** downloads `home-care-reminders.ics`.
- Save a test session, then check *Forms → test-session*.

Never put the API key in `index.html` or commit it to the repo.
