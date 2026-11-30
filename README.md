# FastAPI Blog

A simple blog project built with **FastAPI**, **Jinja2**, and **HTML/CSS**.  
This project is based on Corey Schafer's FastAPI Templates tutorial and is being extended with additional features as part of my learning journey.

## Features

- FastAPI web framework
- Jinja2 templating
- HTML templates
- Static files (CSS, images, JavaScript)
- Responsive layout
- Modern and clean UI

## Tech Stack

- Python
- FastAPI
- Jinja2
- Uvicorn
- HTML
- CSS
- uv (Python package manager)

## Project Structure

```text
FastAPI-02-Templates-Blogs/
│
├── main.py
├── pyproject.toml
├── uv.lock
├── .python-version
├── templates/
│   ├── home.html
│   └── layout.html
│
├── static/
│   ├── css/
│   ├── images/
│   └── ...
│
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/porya1386/FastAPI-02-Templates-Blogs.git
cd FastAPI-02-Templates-Blogs
```

### 2. Install dependencies

Make sure [uv](https://docs.astral.sh/uv/) is installed.

```bash
uv sync
```

This command automatically creates a virtual environment and installs the project dependencies.

### 3. Run the application

```bash
uv run fastapi dev main.py
```

### 4. Open in your browser

Visit:

```text
http://127.0.0.1:8000
```

## Development

Add new dependencies using uv:

```bash
uv add package-name
```

Add development dependencies:

```bash
uv add --dev package-name
```

Run the development server:

```bash
uv run fastapi dev main.py
```

## Learning Goals

This project is a practical way to learn and improve my skills in:

- Building web applications with FastAPI
- Working with Jinja2 templates
- Organizing static files
- Backend development with Python
- Git and GitHub workflow
- Building a blog application step by step

## Credits

The initial project structure and template concepts are inspired by Corey Schafer's FastAPI tutorial.

Original repository:  
https://github.com/CoreyMSchafer/FastAPI-02-Templates

## License

This project is intended for educational purposes.
