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

Each package lives in `packages/<name>` with its own `package.json`, README and changelog. Packages are published from `main` after their pull request is merged:

```bash
npm publish --workspace packages/<name> --access public
```
