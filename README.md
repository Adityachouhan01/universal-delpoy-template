# GitHub Pages deployment template

Copy the contents into your project's repository root, including the hidden .github directory. Merge existing README and ignore rules. Review conflicting deployment workflows before enabling this one. Add your website files alongside the template or in a nested folder. The template alone contains no website.

1. In GitHub Desktop review the changed files, including .github/workflows/deploy.yml and .github/pages.py, commit to the default branch and push. For browser uploads, verify both paths in the repository after upload. If hidden files were skipped, use Add file → Create new file and enter each full path and its contents.
2. In Settings → Pages → Build and deployment choose GitHub Actions.
3. Open Actions → Deploy static site → Run workflow on the default branch. Subsequent pushes there deploy automatically. Open the URL from the deploy job.

## Choosing a project

A single nested HTML site or npm app is detected automatically. For multiple candidates or a multipage site with several index files, create pages.config.json at the repository root, for example `{"root":"website"}`. Set root to "." for the repository root. Static HTML needs a lowercase index.html. For source projects commit package-lock.json and a working npm build script. Vite gets the Pages base argument and CRA gets PUBLIC_URL. Node 22 is selected in the workflow.

For another generator configure a fully static export, read PAGES_BASE in its configuration, and use e.g. `{"root":"frontend","output":"out"}`. Output is relative to the project and must be generated fresh. Server rendering, API routes and backend processes require separate hosting. Workspace installs, custom build commands and other package managers require adapting the build script.

## Avoiding blank pages

Use relative asset URLs for plain HTML. Project sites usually live under /repository-name/. For React client routes use HashRouter for refreshable links such as /repository-name/#/about. History routing needs pre-rendered route files or a deliberate fallback strategy. A router basename alone cannot serve missing files.

Open the first failed build step for the offending project or asset. Check the browser console and Network tab for runtime errors and missing requests. Validation checks local HTML script, image and stylesheet references. CSS URLs, dynamic imports and application behavior still need browser testing.

Only common browser asset extensions listed in .github/pages.py are staged. JSON data, PDFs, source maps, hidden files and development directories are excluded by default. Review and extend the asset list for your own public files. Keep private material outside the selected site. Browser bundles and allowed files are public, including any keys embedded in them. Only run builds for projects and dependencies you trust.

The empty template skips deployment successfully. Add a project to activate publishing. The workflow uses Node 24.
