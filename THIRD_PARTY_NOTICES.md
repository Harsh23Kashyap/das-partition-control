# Third-party notices

## Unslop (design review method)

The site's design was reviewed against the list of signs in Unslop by Damir Sokolovsky (https://github.com/heydamir/unslop, commit 620163e, files skills/unslop/SKILL.md and skills/unslop/references/signs.md), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). No Unslop text or code is copied into the site; the review and the fixes it led to are recorded in website/UNSLOP_REVIEW.md.

## Site build tools

website/ is built with Vite 7.3.8 (MIT) and TypeScript 5.9.3 (Apache-2.0); Vite runs esbuild 0.28.2 (MIT) and Rollup 4.69.2 (MIT). They are development dependencies installed from npm into website/node_modules and are not copied into the package's own files. The built script in website/dist includes Vite's small module preload helper (MIT).

## Python dependencies

environment/uv.lock pins torch 2.15.0 (BSD-3-Clause), numpy 1.26.4 (BSD-3-Clause) and pytest 8.3.5 (MIT). uv installs them from PyPI into environment/.venv; none of their code is copied into the package's own files.

## Paper and code that were read

- The paper, arXiv 2303.02536v4, is licensed CC BY 4.0. The site quotes its title and restates its method and Table 1 result in our own words.
- pyvene (https://github.com/stanfordnlp/pyvene, commit 9e333904dcf9e597ca76170010d17f4d4580de8d) is licensed Apache-2.0. Its DAS tutorial notebook was read for the training setup and the input samplers; pyvene was not installed or run.
