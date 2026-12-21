FROM gcc:14-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends \
    clang-14 clang-format-14 clang-tidy-14 python3-clang-14 python3-yaml \
    && rm -rf /var/lib/apt/lists/*
RUN python3 -I -c "import yaml; from clang.cindex import Index; Index.create()"
