import {pathToFileURL} from "node:url";
const base="C:/Users/lambd/.codex/plugins/cache/openai-primary-runtime/presentations/26.1221.11919/skills/presentations";
const {finalizePresentation}=await import(pathToFileURL(base+"/container_tools/artifact_tool_utils.mjs").href);
const root=process.cwd().replaceAll("\\","/");
const python="C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1218-836-0_26.1218.836.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe";
process.env.RUNTIME_NODE_MODULES="C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1221-1159-0_26.1221.1159.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules";
const result=await finalizePresentation({
 workspaceDir:root,
 candidatePath:root+"/Remaining_Work/part8/Project_Presentation_Working.pptx",
 finalPath:root+"/Remaining_Work/part8/Project_Presentation_Reviewed.pptx",
 pythonExecutable:python,
 integrityValidatorPath:base+"/container_tools/inspect_presentation_package_integrity.py",
 layoutValidatorPath:base+"/container_tools/inspect_presentation_layout_geometry.py",
 explicitTotalSlideCount:7,
 layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-bullet-geometry"],
 fontPolicy:{basis:"design",families:["Inter"]},
 verifyArtifactToolImport:true,
 receiptPath:root+"/tmp/presentation_validation.json"
});
console.log(result);
