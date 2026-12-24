# Sahaay (ai-course-demo-1)

A small customer-support demo website built with React and Vite.
All data is fictional. FAQs are read from a Supabase database. There is no live AI or login.

## Start the website

You need Node.js installed. Open PowerShell in this folder and run:

```powershell
npm.cmd install
npm.cmd run dev
```

Open the address it prints, usually http://localhost:5173.
To stop the website, press `Ctrl + C` in PowerShell.

(`npm.cmd` is used because Windows often blocks plain `npm` in PowerShell.)

## Connect Supabase

1. Run the file in `supabase/migrations` once in the Supabase SQL Editor. Then run `supabase/seed.sql` to add 20 more fictional FAQs.
2. Copy `.env.example` to `.env.local` if you don't have that file yet.
3. Fill in your Project URL and publishable key, then restart the website.

Never use a secret key, service_role key or database password in this project.
If Supabase can't be reached, the page says so and shows built-in sample FAQs.

## What to edit

- FAQ cards and answers: the `faq_entries` table in the Supabase Table Editor
- `src/getReply.js`: how the chat matches words to an FAQ
- `src/demoData.js`: the welcome message and backup FAQs
- `src/App.jsx`: the page layout and chat behaviour
- `src/styles.css`: colours, spacing and fonts
- `src/HolidayEffects.jsx`: the confetti, snow and lights shown by the Ritu button
