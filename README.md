# neuralinc-packages

Monorepo for NeuralInc's open-source npm packages, published under the `@neuralinc` scope.

| Package | Description |
| --- | --- |
| [`@neuralinc/code-runner`](packages/code-runner) | Run and judge user code (JavaScript, Python, C++, Java) entirely in the browser. |

## Working in this repo

```bash
npm install          # installs every workspace
npm run build        # builds every package
npm test             # runs every package's tests
```

Each package lives in `packages/<name>` with its own `package.json`, README and changelog.

## Publishing

Packages publish from GitHub Actions ([`.github/workflows/publish.yml`](.github/workflows/publish.yml)) when a change under `packages/` lands on `main`. The workflow publishes every non-private package whose `version` is not on npm yet, with [provenance](https://docs.npmjs.com/generating-provenance-statements), and skips the rest. To release, bump the version (and the changelog) in a pull request and merge it.

One-time setup: create an npm access token that can publish to the `@neuralinc` scope, and save it as the repository secret `NPM_TOKEN` (Settings → Secrets and variables → Actions). The workflow can also be started by hand from the Actions tab.
