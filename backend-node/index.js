const chokidar = require("chokidar");
const axios = require("axios");
const path = require("path");
const fs = require("fs");

const watchFolder = path.resolve(__dirname, "../watch-folder");

console.log(`🚀 Sistemul de Organizare Universal pornit...`);
console.log(`👀 Monitorizez: ${watchFolder}`);

// Configurare Watcher
const watcher = chokidar.watch(watchFolder, {
  ignored: /(^|[\/\\])\../, // ignoră fișierele ascunse
  persistent: true,
  ignoreInitial: true,
  depth: 0, // CRITIC: prevenim buclele infinite când creăm sub-foldere
  awaitWriteFinish: {
    stabilityThreshold: 2000, // Am crescut la 2s pentru a permite PDF-urilor mari să se salveze complet
    pollInterval: 100,
  },
});

watcher.on("add", async (filePath) => {
  const fileName = path.basename(filePath);
  const extension = path.extname(filePath).toLowerCase();

  // Evităm procesarea fișierelor de sistem sau temporare dacă apar
  if (fileName === "Thumbs.db" || fileName === ".DS_Store") return;

  console.log(`\n📄 Fișier detectat (${extension}): ${fileName}`);

  try {
    // Cerere către FastAPI (noul punct de intrare universal)
    const response = await axios.post("http://localhost:8000/analyze", {
      file_path: filePath, // Am schimbat din image_path în file_path pentru consistență OOP
    });

    const categoria = response.data.categorie || "Unclassified";
    console.log(`🤖 Clasificare AI: ${categoria}`);

    // Logica de mutare
    const targetDir = path.join(watchFolder, categoria);

    // Creăm folderul dacă nu există
    if (!fs.existsSync(targetDir)) {
      fs.mkdirSync(targetDir, { recursive: true });
    }

    const newPath = path.join(targetDir, fileName);

    // Mutare fișier cu mecanism de siguranță
    try {
      // Dacă fișierul destinație există deja, adăugăm un timestamp să nu îl suprascriem
      let finalPath = newPath;
      if (fs.existsSync(newPath)) {
        const timestamp = Date.now();
        finalPath = path.join(targetDir, `${timestamp}_${fileName}`);
      }

      fs.renameSync(filePath, finalPath);
      console.log(`✅ Organizat cu succes în: /${categoria}`);
    } catch (moveErr) {
      console.error(`❌ Eroare la mutarea fișierului: ${moveErr.message}`);
    }
  } catch (err) {
    if (err.code === "ECONNREFUSED") {
      console.error("❌ Eroare: Serverul Python (FastAPI) nu este pornit!");
    } else {
      console.error(
        `⚠️ Eroare la procesare: ${err.response?.data?.detail || err.message}`,
      );
    }
  }
});

// Gestionare erori watcher
watcher.on("error", (error) => console.log(`Watcher error: ${error}`));
