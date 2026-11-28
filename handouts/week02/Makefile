# Build student and solutions handouts (run `make` in this folder)
SRC = week02_handout

all: $(SRC).pdf $(SRC)_solutions.pdf

$(SRC).pdf: $(SRC).tex
	pdflatex -interaction=nonstopmode -halt-on-error $(SRC) >/dev/null
	pdflatex -interaction=nonstopmode -halt-on-error $(SRC) >/dev/null

$(SRC)_solutions.pdf: $(SRC).tex
	pdflatex -interaction=nonstopmode -halt-on-error -jobname=$(SRC)_solutions "\def\withsolutions{}\input{$(SRC)}" >/dev/null
	pdflatex -interaction=nonstopmode -halt-on-error -jobname=$(SRC)_solutions "\def\withsolutions{}\input{$(SRC)}" >/dev/null

clean:
	rm -f *.aux *.log *.out *.toc
