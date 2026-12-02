set positional-arguments

# Build the rule-pack archive for consumers such as Aether.
package output="build/tax_rule_packs.zip":
    python3 scripts/pack_zip.py "{{output}}"
