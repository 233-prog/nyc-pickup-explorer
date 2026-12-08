# NYC Pickup Explorer — CS 230

## Windows / VS Code
1. Extract the ZIP and open the extracted folder in VS Code (File > Open Folder).
2. Open Terminal > New Terminal. Run `dir` and check that app.py, requirements.txt and the CSV are present.
3. Run `python -m pip install -r requirements.txt` (replace python with py if necessary).
4. Run `python test_project.py`. All three checks should print PASS.
5. Run `python -m streamlit run app.py`. Open http://localhost:8501 if the browser does not open. Use Ctrl+C to stop.

## Test in the browser
- Overview and charts, all five bases, All hours, April 1–30 2014: 3,000 pickups, five bars (1204, 965, 572, 206, 53) and 24 hourly points.
- Remove all bases: warning 'Select at least one dispatch base.' Restore all five bases.
- Select Night (10 PM–5:59 AM), all bases and full dates: 542 pickups. Switch to Pickup heat map to confirm the map renders and supports zooming/panning. The map needs network access for tiles and JavaScript assets.
- Record your own browser observations in Worksheet 3; test_results.txt records automated checks only.

## Deploy to Streamlit Community Cloud
1. Sign into https://github.com and create a repository at https://github.com/new (e.g. nyc-pickup-explorer). Initialize it with a README if desired. Use public visibility only if course rules permit publishing the source and dataset; otherwise use a private repo and arrange viewer access.
2. Upload app.py, requirements.txt, uber_nyc_pickups_april2014_sample.csv to the repository root. Optionally upload test_project.py and this README. Do not upload completed worksheets or the ZIP itself to a public repo.
3. Commit the files to the main branch. Confirm the actual branch name on GitHub.
4. Visit https://share.streamlit.io and sign in with GitHub. Authorize repository access if prompted.
5. Create app > Yup, I have an app. Select your repository, main branch (or actual branch), and app.py as main file path. Choose a supported Python version, such as 3.12 if available, and optionally set an available app subdomain.
6. Deploy. Check the logs if launch fails. Once the app opens, copy its actual https://...streamlit.app URL. Repeat the three browser checks on the deployed app and verify the instructor can access it (incognito if public).
7. Update the section and actual App URL in the app.py docstring and Worksheet 4, and commit the code edit to GitHub. Add the #[DEPLOY] skill comment only after deployment and verification. Update your local copy to match.

Official docs: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

## Worksheet alignment
Questions: pickup totals by dispatch base (bar), hour-of-day counts (line), coordinate density (Folium heat map). Shared inputs: time window, bases, dates. Counts refer to a historical 3,000-row sample, not citywide totals. Base codes are dispatch identifiers, not neighbourhoods. Overnight filters use calendar dates.

Candidate skill locations (line numbers unchanged from earlier worksheet):
- #[STR_CLEAN] IDENTIFY & EXPLAIN, load_data(), lines 28–40.
- #[LOOP_VS_PANDAS] IDENTIFY & EXPLAIN, base_counts(), lines 61–71.
- #[DICT_DRIVEN] AUGMENT, WINDOWS, lines 18–25. Personally extend the dictionary, e.g. add a 7–9 AM commute window, and test that it appears and filters correctly.
- #[INPUT_CHECK] AUGMENT, selection_message(), lines 74–84. Personally extend validation; e.g. add checks for invalid dates before comparing them, with a clear message, and test a malformed date selection directly in Python.
- #[AI_REWRITE] REVISE / REWRITE, select_pickups(), lines 43–51. Compare the naive between() method with the two-branch solution for midnight, and write your own understood revision and test it.
- #[DEPLOY] required after actual deployment. Ask instructor whether it counts among the five.
Candidate comments are not proof of student-authored contributions. After inspecting and completing your own work, write the final skill tag/method/explanation comments and update Worksheet 4 line ranges. Extra credit not assumed. The downloadable CSV is not claimed as a verified FILE_IO writing skill.

## Submission
Confirm instructor permission for the selected dataset. Fill in your section. Use Word versions of Worksheets 2–4 in the final ZIP, and complete Worksheet 5 independently as instructed; follow the earlier deadline if the worksheet and assignment timing conflict. Keep your worksheet decisions honest, and update the evidence after changing code. No public app has been deployed from this environment. Automated data checks passed; Streamlit could not be installed here, so UI tests remain for you to perform.
