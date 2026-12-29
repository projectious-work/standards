import { defineConfig } from "eslint/config";
import { importX } from "eslint-plugin-import-x";
import jsdoc from "eslint-plugin-jsdoc";
import tseslint from "typescript-eslint";

export default defineConfig(
  { ignores: [".standards/", ".agents/", ".claude/"] },
  { linterOptions: { reportUnusedDisableDirectives: "error" } },
  tseslint.configs.strictTypeChecked,
  tseslint.configs.stylisticTypeChecked,
  {
    languageOptions: {
      parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname },
    },
    plugins: { "import-x": importX, jsdoc },
    rules: {
      complexity: ["error", 15],
      "import-x/no-default-export": "error",
      "jsdoc/require-jsdoc": ["error", { publicOnly: true }],
      "max-lines-per-function": ["error", { max: 100, skipBlankLines: true, skipComments: true }],
      "no-restricted-imports": [
        "error",
        {
          paths: [
            { name: "moment", message: "LNG-TS-012: use date-fns" },
            { name: "request", message: "LNG-TS-012: use fetch" },
          ],
        },
      ],
      "no-restricted-syntax": [
        "error",
        { selector: "TSEnumDeclaration", message: "LNG-TS-017: use a union of string literals" },
        {
          selector: "NewExpression[callee.name='Date'][arguments.length>1]",
          message: "LNG-TS-026: depends on the time zone of the machine; use Date.UTC",
        },
      ],
    },
  },
  { files: ["*.config.js"], rules: { "import-x/no-default-export": "off" } },
);
