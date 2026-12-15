// rea setup 이 만든 REA MCP 등록 항목에 REA_APKTOOL_COMMAND 를 추가한다 (다른 내용은 그대로, 백업 후).
// 사용: node rea_add_apktool_env.js <claude_code|codex> <apktool 경로>
const fs = require("fs"), path = require("path");
const [client, apk] = process.argv.slice(2);
const KEY = "REA_APKTOOL_COMMAND";
function backup(p) { fs.copyFileSync(p, p + ".app-flow-kit.bak"); return p + ".app-flow-kit.bak"; }

if (client === "claude_code") {
  const p = path.join(process.env.HOME, ".claude.json");
  if (!fs.existsSync(p)) process.exit(0);
  const d = JSON.parse(fs.readFileSync(p, "utf8")), r = d.mcpServers && d.mcpServers.rea;
  if (!r) { console.log("  [claude_code] rea 등록 항목이 없어 apktool 경로는 건너뜀"); process.exit(0); }
  if (r.env && r.env[KEY] === apk) process.exit(0);
  const b = backup(p);
  r.env = Object.assign({}, r.env || {}, { [KEY]: apk });
  fs.writeFileSync(p, JSON.stringify(d, null, 2));
  console.log(`  [claude_code] ${KEY} 추가함 (백업: ${b})`);
} else if (client === "codex") {
  const p = path.join(process.env.CODEX_HOME || path.join(process.env.HOME, ".codex"), "config.toml");
  if (!fs.existsSync(p)) process.exit(0);
  const lines = fs.readFileSync(p, "utf8").split("\n");
  const isHeader = l => /^\s*\[/.test(l);
  const hdrRea = lines.findIndex(l => /^\s*\[mcp_servers\.(rea|"rea")\]\s*$/.test(l));
  if (hdrRea < 0) { console.log("  [codex] [mcp_servers.rea] 가 없어 apktool 경로는 건너뜀"); process.exit(0); }
  const line = `${KEY} = ${JSON.stringify(apk)}`;
  const manual = () => console.log(`  [codex] 자동으로 넣지 못했습니다. ${p} 의 [mcp_servers.rea.env] 에 직접 추가하세요: ${line}`);
  // [mcp_servers.rea] 본문에 env = { ... } 인라인 표가 있으면 손대지 않는다
  let i = hdrRea + 1;
  for (; i < lines.length && !isHeader(lines[i]); i++) if (/^\s*env\s*=/.test(lines[i])) { manual(); process.exit(0); }
  const hdrEnv = lines.findIndex(l => /^\s*\[mcp_servers\.(rea|"rea")\.env\]\s*$/.test(l));
  if (hdrEnv >= 0) {
    let j = hdrEnv + 1, at = -1;
    for (; j < lines.length && !isHeader(lines[j]); j++) if (new RegExp(`^\\s*${KEY}\\s*=`).test(lines[j])) at = j;
    if (at >= 0 && lines[at].trim() === line) process.exit(0);
    const b = backup(p);
    if (at >= 0) lines[at] = line; else lines.splice(hdrEnv + 1, 0, line);
    fs.writeFileSync(p, lines.join("\n"));
    console.log(`  [codex] ${KEY} 추가함 (백업: ${b})`);
  } else {
    while (i > hdrRea + 1 && lines[i - 1].trim() === "") i--;  // 빈 줄 앞에 넣는다
    const b = backup(p);
    lines.splice(i, 0, "", "[mcp_servers.rea.env]", line);
    fs.writeFileSync(p, lines.join("\n"));
    console.log(`  [codex] [mcp_servers.rea.env] ${KEY} 추가함 (백업: ${b})`);
  }
}
