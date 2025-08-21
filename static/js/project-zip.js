// This file will be placed in static/js/ and loaded in index.html for ZIP import/export
// Requires JSZip (https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js)

window.ProjectZip = {
    exportProject: async function(tasks, pdfFile) {
        const zip = new JSZip();
        zip.file('project.json', JSON.stringify({tasks: tasks, pdfName: pdfFile ? pdfFile.name : null}, null, 2));
        if (pdfFile) {
            const pdfData = await pdfFile.arrayBuffer();
            zip.file(pdfFile.name, pdfData);
        }
        const blob = await zip.generateAsync({type: 'blob'});
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'project.zip';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    },
    importProject: async function(file, onLoad) {
        const zip = new JSZip();
        const loaded = await zip.loadAsync(file);
        let projectData = null, pdfBlob = null, pdfName = null;
        for (const fname of Object.keys(loaded.files)) {
            if (fname.endsWith('.json')) {
                const text = await loaded.files[fname].async('string');
                projectData = JSON.parse(text);
                pdfName = projectData.pdfName;
            } else if (fname.endsWith('.pdf')) {
                pdfBlob = await loaded.files[fname].async('blob');
            }
        }
        onLoad(projectData, pdfBlob, pdfName);
    }
};
