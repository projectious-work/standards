# Workshop

The site of a workshop: plain HTML, CSS, and JavaScript from the folder `site/`, without a build
and without packages. Browsers load scripts from the site itself only.

The server takes `POST /register` with a form or with JSON: `name`, `mail`, `phone`, `seats`.

- `204`: registered
- `422`: something is wrong, for example `{"errors": {"phone": "This number has too few digits."}}`
