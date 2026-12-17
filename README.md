# neuralinc-packages

Monorepo for NeuralInc's open-source npm packages, published under the `@neuralinc1` scope.

| Package | Description | License |
| --- | --- | --- |
| [`@neuralinc1/code-runner`](packages/code-runner) | Run and judge user code (JavaScript, Python, C++, Java) entirely in the browser. | MIT |
| [`@neuralinc1/india-billing-dictionary`](packages/india-billing-dictionary) | Machine-readable dictionary of Indian billing (GST/TDS/TCS, 55 industries, states, documents, units, trade terms) with detection and lookup helpers. | AGPL-3.0-or-later |

## Working in this repo

```bash
npm install          # installs every workspace
npm run build        # builds every package
npm test             # runs every package's tests
```

Each package lives in `packages/<name>` with its own `package.json`, README, changelog and `LICENSE`. Each package is licensed separately: the root [`LICENSE`](LICENSE) (MIT) covers the repository tooling and any package without its own `LICENSE` file, and a package's own `LICENSE` and `package.json` `license` field take precedence for that package.

## Publishing

Packages publish from GitHub Actions ([`.github/workflows/publish.yml`](.github/workflows/publish.yml)) when a change under `packages/` lands on `main`. The workflow publishes every non-private package whose `version` is not on npm yet and skips the rest. It signs in with [npm Trusted Publishing](https://docs.npmjs.com/trusted-publishers) (OIDC), so no npm token is stored in GitHub, and provenance is attached automatically. To release, bump the version and the changelog, then push to `main`. The workflow can also be started by hand from the Actions tab.

Adding a new package:

1. Publish its first version once from your own machine: `npm login`, then `npm publish --workspace packages/<name> --access public`.
2. On npmjs.com, open the package's Settings, add a Trusted Publisher for GitHub Actions with repository `akshaybankapure/neuralinc-packages` and workflow `publish.yml`, and allow `npm publish`.
