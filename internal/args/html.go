package args

const htmlHelp = `Generate a self-contained interactive HTML register map.

Flags:
  -help        Display help.

Parameters:
  -path        Output directory. Defaults to the global output path.
  -reg-name    Output filename. Defaults to 'reg.html'.
`

var Html html

type html struct {
	Present bool
	Path    string
	RegName string
}

func isValidFlagHtml(flag string) bool {
	return flag == "-help"
}

func isValidParamHtml(param string) bool {
	return param == "-path" || param == "-reg-name"
}

func setParamHtml(arg string) {
	switch param {
	case "-path":
		Html.Path = arg
	case "-reg-name":
		Html.RegName = arg
	}
}

func postprocessHtml() {
	if Html.Path == "" {
		Html.Path = Path
	}
	if Html.RegName == "" {
		Html.RegName = "reg.html"
	}
}
