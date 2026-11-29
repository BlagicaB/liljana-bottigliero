# liljanabottigliero.com

Yana Bottigliero's portfolio site. Static HTML on GitHub Pages, custom domain via `CNAME`.

- `template.html` is the page layout. `build.py` holds the portfolio pieces and awards and writes `index.html`.
- To add a clip or award: edit the `WORKS` or `AWARDS` list in `build.py`, then run `python3 build.py index.html template.html`.
- Images live in `files/img/`, PDFs in `files/pdf/`.
- Push to `main` to deploy.

## Blog

- Each post is a text file in `posts/` (see `posts/the-ethnic-gilmore-girls.txt`): `title`, `date`, optional `image` (a file in `files/img/`) and `image_caption`, `description`, then `---` and the body.
- Blank lines separate paragraphs, a line of `***` is a section break, `*text*` is italic.
- Run `python3 build_blog.py` then `python3 build.py index.html template.html` (the front page shows the latest post), then push.
