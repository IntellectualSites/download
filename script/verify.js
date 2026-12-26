// Adds a copyable command to every archived jar that downloads it and checks its MD5.
// Reads the download link and the MD5 from the row, so new rows need no extra markup.
function commandFor(url, md5) {
	var file = decodeURIComponent(url.split("/").pop());
	return 'curl -fLO "' + url + '" && echo "' + md5 + "  " + file + '" | md5sum -c -';
}

function add(parent, tag, className, text) {
	var element = document.createElement(tag);
	if (className) element.className = className;
	if (text) element.textContent = text;
	parent.appendChild(element);
	return element;
}

function addCommand(parent, command) {
	var line = add(parent, "div", "command");
	var code = add(line, "code", "", command);
	var button = add(line, "button", "", "Copy");
	button.type = "button";
	button.setAttribute("aria-label", "Copy download command");
	button.addEventListener("click", async function () {
		try {
			await navigator.clipboard.writeText(command);
			button.textContent = "Copied";
		} catch (e) {
			// Clipboard blocked: select the command so it can be copied by hand
			window.getSelection().selectAllChildren(code);
			button.textContent = "Selected";
		}
		setTimeout(function () { button.textContent = "Copy"; }, 2000);
	});
}

document.querySelectorAll(".file").forEach(function (row) {
	var link = row.querySelector("a[download]");
	var md5 = row.querySelector("code");
	if (!link || !md5) return;

	var details = add(row, "details", "verify");
	add(details, "summary", "", "Download and verify with curl");
	add(details, "p", "muted", "For Linux and macOS. Prints OK if the MD5 matches.");
	addCommand(details, commandFor(link.href, md5.textContent));
});
