import { defineConfig } from "eslint/config";
import { importX } from "eslint-plugin-import-x";
import jsdoc from "eslint-plugin-jsdoc";
import tseslint from "typescript-eslint";

export default defineConfig(
  { ignores: [".standards/", ".agents/", ".claude/"] },
  tseslint.configs.strictTypeChecked,
  tseslint.configs.stylisticTypeChecked,
  {
    languageOptions: {
      parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname },
    },
    plugins: { "import-x": importX, jsdoc },
    rules: {
      "import-x/no-default-export": "error",
      "jsdoc/require-jsdoc": ["error", { publicOnly: true }],
      "max-lines-per-function": ["error", { max: 100, skipBlankLines: true, skipComments: true }],
      "no-restricted-syntax": [
        "error",
        { selector: "TSEnumDeclaration", message: "LNG-TS-017: use a union of string literals" },
      ],
    },
  },
  { files: ["*.config.js"], rules: { "import-x/no-default-export": "off" } },
);
