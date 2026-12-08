# Hucks · Software development and ethical hacking

A personal portfolio for Hucks, covering software projects, systems programming, cybersecurity, and engineering work history. The Coder / Hacker switch reuses the portrait from the original portfolio.

[Visit the portfolio](https://hucksapp.github.io/hucksWare/)

## Local preview

With Node.js 18 or newer, run `npm start` and open the local URL it prints. All page content, images, scripts and fonts live in `site/`. The project runs without installing packages.

## Build and publish

`npm run build` copies the static site to `build/`. Serve that directory at a domain root or under `/hucksWare/`. The two case studies have their own HTML pages, and the app collection also works with JavaScript disabled.

`npm run deploy` publishes the contents of `build/` to the existing `gh-pages` branch using your configured `origin` remote and Git credentials. Save source changes to `master` separately.

The field illustrations are original portfolio artwork. Instrument Serif is distributed under the SIL Open Font License included in `site/assets/`.
