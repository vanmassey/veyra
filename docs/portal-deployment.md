# Public portal deployment

The public portal is a static site in \`website/\`. Its national indicators are loaded from the version-controlled \`state/national.json\` file.

## One-time repository setting

In the repository on GitHub:

1. Open **Settings**.
2. Select **Pages** under **Code, planning, and automation**.
3. Under **Build and deployment**, set **Source** to **GitHub Actions**.

GitHub requires this source selection before a custom Actions workflow can publish the site. The repository is public, so it is eligible for GitHub Pages on GitHub Free.

## Automatic deployment

After the source is selected, the \`Deploy national portal\` workflow publishes the contents of \`website/\` when portal files change on \`main\`. It can also be run manually from the Actions tab.

The expected project URL is:

\`https://vanmassey.github.io/veyra/\`

Do not treat the site as live until the workflow reports a successful deployment and the URL responds. The source code remains available at [website/index.html](../website/index.html).

## Permissions

The workflow has only the permissions required to read repository content and publish a Pages deployment: \`contents: read\`, \`pages: write\`, and \`id-token: write\`.
