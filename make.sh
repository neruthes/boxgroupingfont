#!/bin/bash


case $1 in
    venv )
        python3 -m venv venv
        ;;
    src | src/ )
        mkdir -p _dist
        source venv/bin/activate
        python3 src/main.py
        ;;
    demo )
        typst c --root . --font-path . demo/demo.typ _dist/demo/demo.pdf
        # typst w --root . --font-path . demo/demo.typ _dist/demo/demo.pdf
        ;;
esac