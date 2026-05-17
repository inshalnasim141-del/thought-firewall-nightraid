import { NextRequest, NextResponse } from "next/server";
import { spawn } from "child_process";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Content-Type": "application/json",
};

// Run Python analysis via subprocess (for `next dev`)
function runPython(content: string): Promise<string> {
  return new Promise((resolve, reject) => {
    const libDir = path.join(__dirname, "../../../../api/lib");
    const pythonCommand =
      process.env.PYTHON || process.env.PYTHON_PATH ||
      (process.platform === "win32" ? "python" : "python3");

    const py = spawn(pythonCommand, [
      "-c",
      `
import sys, json
sys.path.insert(0, ${JSON.stringify(libDir)})
from orchestrator import OrchestratorAgent
data = json.loads(sys.stdin.read())
orch = OrchestratorAgent()
result = orch.analyze(data['content'])
print(json.dumps(result))
`.trim(),
    ]);

    let stdout = "";
    let stderr = "";

    py.stdout.on("data", (d: Buffer) => (stdout += d.toString()));
    py.stderr.on("data", (d: Buffer) => (stderr += d.toString()));

    py.on("close", (code) => {
      if (code === 0 && stdout.trim()) {
        resolve(stdout.trim());
      } else {
        reject(new Error(stderr || `Python exited with code ${code}`));
      }
    });

    py.on("error", reject);
    py.stdin.write(JSON.stringify({ content }));
    py.stdin.end();

    setTimeout(() => {
      py.kill();
      reject(new Error("Analysis timed out after 25s"));
    }, 25000);
  });
}

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const content = (body.content || "").trim();

    if (!content) {
      return NextResponse.json(
        { error: "Missing content", message: "Please provide non-empty content." },
        { status: 400, headers: CORS }
      );
    }

    const raw = await runPython(content);
    const result = JSON.parse(raw);
    return NextResponse.json(result, { headers: CORS });
  } catch (error) {
    const msg = error instanceof Error ? error.message : "Analysis failed";
    console.error("[analyze]", msg);
    return NextResponse.json({ error: msg }, { status: 500, headers: CORS });
  }
}

export async function OPTIONS() {
  return new NextResponse(null, {
    status: 200,
    headers: {
      "Access-Control-Allow-Origin": "*",
      "Access-Control-Allow-Methods": "POST, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type",
    },
  });
}
