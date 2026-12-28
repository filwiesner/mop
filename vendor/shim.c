// Flattens a tree-sitter syntax tree so Blood makes one call per file.
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include "tree_sitter/api.h"

const TSLanguage *tree_sitter_swift(void);

typedef struct {
  uint64_t start, end, next;
  uint32_t symbol, flags;
} MopNode;

enum { MOP_NAMED = 1, MOP_ERROR = 2, MOP_MISSING = 4 };
enum { MOP_MAX_DEPTH = 4096 };

// Syntax errors use symbol 65535; give them the number after the grammar's last one instead.
static uint32_t symbol_of(TSNode node) {
  return ts_node_is_error(node) ? ts_language_symbol_count(tree_sitter_swift()) : ts_node_symbol(node);
}

// Writes up to `cap` nodes in preorder; `next` is the index just past a node's subtree.
// Returns the number of nodes in the tree, or -1 if it could not be parsed.
int64_t mop_parse(const uint8_t *src, size_t len, MopNode *out, size_t cap) {
  if (len > UINT32_MAX) return -1;
  TSParser *parser = ts_parser_new();
  TSTree *tree = NULL;
  if (ts_parser_set_language(parser, tree_sitter_swift()))
    tree = ts_parser_parse_string(parser, NULL, (const char *)src, (uint32_t)len);
  if (!tree) {
    ts_parser_delete(parser);
    return -1;
  }
  TSTreeCursor cursor = ts_tree_cursor_new(ts_tree_root_node(tree));
  size_t open[MOP_MAX_DEPTH];
  size_t depth = 0, count = 0;
  int64_t result = -1;
  for (;;) {
    TSNode node = ts_tree_cursor_current_node(&cursor);
    size_t index = count++;
    if (index < cap) {
      out[index] = (MopNode){
          ts_node_start_byte(node), ts_node_end_byte(node), index + 1, symbol_of(node),
          (ts_node_is_named(node) ? MOP_NAMED : 0) | (ts_node_is_error(node) ? MOP_ERROR : 0) |
              (ts_node_is_missing(node) ? MOP_MISSING : 0)};
    }
    if (ts_tree_cursor_goto_first_child(&cursor)) {
      if (depth == MOP_MAX_DEPTH) goto done;
      open[depth++] = index;
      continue;
    }
    while (!ts_tree_cursor_goto_next_sibling(&cursor)) {
      if (depth == 0) {
        result = (int64_t)count;
        goto done;
      }
      ts_tree_cursor_goto_parent(&cursor);
      size_t closed = open[--depth];
      if (closed < cap) out[closed].next = count;
    }
  }
done:
  ts_tree_cursor_delete(&cursor);
  ts_tree_delete(tree);
  ts_parser_delete(parser);
  return result;
}

// Copies a node type's name into `out`. Returns its length, or -1 past the last symbol.
int64_t mop_symbol_name(uint32_t symbol, uint8_t *out, size_t cap) {
  uint32_t count = ts_language_symbol_count(tree_sitter_swift());
  if (symbol > count) return -1;
  const char *name = symbol == count ? "ERROR" : ts_language_symbol_name(tree_sitter_swift(), symbol);
  size_t len = name ? strlen(name) : 0;
  if (len > cap) len = cap;
  if (len) memcpy(out, name, len);
  return (int64_t)len;
}
