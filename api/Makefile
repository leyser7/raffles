.PHONY: test lint format package

test:
	uv run pytest --cov --cov-fail-under=80

lint:
	uv run ruff check .
	uv run ruff format --check .

format:
	uv run ruff check --fix .
	uv run ruff format .

package:
	rm -rf package function.zip requirements.txt
	uv export --frozen --no-dev -o requirements.txt
	uv pip install --python-platform aarch64-manylinux_2_28 \
		--python 3.12 --target package -r requirements.txt
	cd package && zip -qr ../function.zip .
	zip -qr function.zip src -x '*__pycache__*'
