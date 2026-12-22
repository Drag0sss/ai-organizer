const chokidar = require("chokidar");
const axios = require("axios");
const path = require("path");
const fs = require("fs");

const watchFolder = path.resolve(__dirname, "../watch-folder");
const apiUrl = process.env.AI_ENGINE_URL || "http://localhost:8000/analyze";

if (!fs.existsSync(watchFolder)) {
  fs.mkdirSync(watchFolder, { recursive: true });
}

console.log("AI Organizer watcher started.");
console.log(`Monitoring directory: ${watchFolder}`);

const watcher = chokidar.watch(watchFolder, {
  ignored: /(^|[\/\\])\../,
  persistent: true,
  ignoreInitial: true,
  depth: 0,
  awaitWriteFinish: {
    stabilityThreshold: 2000,
    pollInterval: 100,
  },
});

watcher.on("add", async (filePath) => {
  const fileName = path.basename(filePath);
  const extension = path.extname(filePath).toLowerCase();

  if (fileName === "Thumbs.db" || fileName === ".DS_Store") return;

  console.log(`\nFile detected (${extension || "no-ext"}): ${fileName}`);

  try {
    const response = await axios.post(apiUrl, {
      file_path: filePath,
    });

    const category = response.data.categorie || "Unclassified";
    console.log(`AI classification: ${category}`);

    const targetDir = path.join(watchFolder, category);

    if (!fs.existsSync(targetDir)) {
      fs.mkdirSync(targetDir, { recursive: true });
    }

    const newPath = path.join(targetDir, fileName);

    try {
      let finalPath = newPath;
      if (fs.existsSync(newPath)) {
        const timestamp = Date.now();
        finalPath = path.join(targetDir, `${timestamp}_${fileName}`);
      }

      fs.renameSync(filePath, finalPath);
      console.log(`Moved to: /${category}`);
    } catch (moveErr) {
      console.error(`Failed to move file: ${moveErr.message}`);
    }
  } catch (err) {
    if (err.code === "ECONNREFUSED") {
      console.error("Error: Python AI Engine (FastAPI) is not running.");
    } else {
      console.error(
        `Processing error: ${err.response?.data?.detail || err.message}`,
      );
    }
  }
});

watcher.on("error", (error) => console.error(`Watcher error: ${error}`));
