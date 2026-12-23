# handapaane

**හඳපානේ** is a Sinhala music library with 2,254 songs, a randomized featured track and a searchable collection of songs about the moon.

## Enable daily view counts

1. Enable YouTube Data API v3 in Google Cloud. Restrict the key to that API. A browser referrer restriction is incompatible with this server job.
2. In [Pages settings](https://github.com/IamIsPra/handapaane/settings/pages) choose **GitHub Actions** as the source.
3. Add a [repository secret](https://github.com/IamIsPra/handapaane/settings/secrets/actions/new) named `YOUTUBE_API_KEY`. Keep the value out of the repository.
4. Open [Handapane daily views](https://github.com/IamIsPra/handapaane/actions/workflows/handapane.yml) and select **Run workflow** on main. Without the key, deployment is skipped.
5. Check that both jobs passed, then visit [the website](https://iamispra.github.io/handapaane/) and verify the Sri Lanka timestamp in the footer.

The schedule targets 03:00 Sri Lanka time daily. GitHub may delay scheduled runs. Each build reads site/songs.json, replaces q with the current cumulative public view count and publishes the result without committing it. Missing counts are omitted while songs are retained. A failed request stops publication. A normal run uses 43 requests for the current catalog. You can switch to Mondays at 03:00 by using '30 21 * * 0' (Sunday UTC).

No secrets are required by the web browser. The build uses Python's standard library. For a local build run python3 scripts/update_views.py in a disposable checkout with the secret supplied via the environment. Use a fresh source checkout for every build.
