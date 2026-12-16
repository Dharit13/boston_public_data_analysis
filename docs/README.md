# Maintaining the Boston briefings

GitHub Pages serves this directory from the default branch. Preview a review branch locally with `python3 -m http.server 8000 --directory docs` from the repository root. Open [the local index](http://localhost:8000/) to see that checkout.

## Regenerate

The eight project directories contain the analysis code, JSON results and publishers. [The root index](../README.md) links to every written summary and source note. To update all pages and summaries using saved results, run the following from the root.

~~~sh
python3 scripts/rebuild.py --publish-only
python3 scripts/rebuild.py --publish-only --check
python3 -m unittest discover -v
python3 scripts/check_site.py
python3 scripts/check_site.py --browser webkit
~~~

- Edit [the shared renderer](../scripts/briefing.py), project publishers and [the food template](../food-safety/briefing.html.in) to change generated content. [The home publisher](../scripts/publish_home.py) also renders the findings table in the root README.
- [The dashboard publisher](../scripts/publish_quality.py) combines source metadata with the eight saved analyses. It runs during the normal manual rebuild. Edit the [dashboard styles](quality/quality.css) and [filter controls](quality/quality.js) directly. The source lists work without JavaScript.
- The [combined 311 tab](311/index.html#tab=combined) compares the same ten services over January–November in both years. Verify the switch dates, service labels and excluded links against the [analysis notes](../311-service-requests/README.md) when updating the snapshot.
- [Styles](assets/style.css) and [browser behavior](assets/ui.js) are shared. Chart.js 4.4.1 loads from jsDelivr. The earnings lookup uses [this source](../employee-earnings/lookup.js).
- [The Canvas generator](../scripts/publish_canvases.py) builds seven standalone previews from the same chart series. The food publisher builds its own aggregate preview.
- Use the shared money formatter for tables and prose. Pass unscaled dollar series with `currency=True` to the chart renderer. Chart axes use compact dollars, and tooltips follow the exact-amount toggle.
- Pass full ordered rankings to horizontal charts and tables with `ranked=True`. The first ten entries appear by default. Search covers every eligible entry and results are paged in groups of 25. Large label and count tables use generated `ranking-data-*.js` files to avoid building thousands of HTML rows. Written summaries link to these interactive rankings. Leave chronological and audit tables unranked.
- Use `ratio(numerator, denominator)` or `change(first, last)` directly in percentage cells to preserve full precision for sorting. Run the browser checks after changing a ranking. [The expected counts](../scripts/ranking_checks.py) come from the source snapshot and should be updated after checking each new extract independently.
- The home page links to a data quality note in each briefing through its `#tab=` fragment. The Playwright check verifies all eight destinations, tab and chart behavior, dollar labels in both modes, navigation, sorting, filters and page width at desktop and phone sizes. It taps four bars with long tooltip text at 320 pixels and rotates an expanded Public Works ranking from landscape to portrait without reloading. Install the browser using the instructions in the root README.
- After GitHub Pages finishes deploying, run `python3 scripts/check_site.py --live` from the matching checkout. This tests the public site against the local release results. The default command serves the checkout on a temporary local port.

Keep raw downloads out of this directory. Verify the source manifest and rerun the full analysis before publishing a different snapshot.

## Continuous integration

[The GitHub Actions template](../scripts/briefings.yml) runs the repository tests and Chromium checks with read-only repository access. It is inactive in the scripts folder. Enabling it under `.github/workflows/` requires an account with workflow write permission. The template uses saved results and synthetic fixtures. The separate release check against 50 source files runs locally.
