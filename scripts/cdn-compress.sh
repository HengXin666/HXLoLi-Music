#!/bin/bash
# 大文本文件 (.ass 等) 预压缩成 .gz, 再由 cdn_split_gzip.py 切成分片. 用法: bash scripts/cdn-compress.sh (需 hx-cdn-forge 的 CLI)

set -e

COMPRESS_DIR="static/cdn/gzip"
STATIC_DIR="static"

# 文本文件扩展名 (适合预压缩的类型)
TEXT_EXTENSIONS="ass ssa srt lrc json xml txt csv html css js svg"

# 最小文件大小 (低于此值不值得预压缩, 因为 CDN 自动 gzip 已足够)
# 100KB — 小于 100KB 的文本文件走 direct 模式 CDN gzip 即可
MIN_SIZE=$((100 * 1024))

echo "=== HXLoLi-Music CDN 文本文件预压缩 ==="
echo ""
echo "  输出: ${COMPRESS_DIR}"
echo "  目标: 文件大小 > ${MIN_SIZE} bytes 的文本文件"
echo "  扩展名: ${TEXT_EXTENSIONS}"
echo ""

# 构建 find 的 -name 条件
FIND_ARGS=""
for ext in $TEXT_EXTENSIONS; do
    if [ -n "$FIND_ARGS" ]; then
        FIND_ARGS="$FIND_ARGS -o"
    fi
    FIND_ARGS="$FIND_ARGS -name *.${ext}"
done

# 查找符合条件的文本文件 (排除 cdn 产物目录, 避免对切片分片做二次压缩)
eval "find \"$STATIC_DIR\" -path \"$STATIC_DIR/cdn\" -prune -o -type f \\( $FIND_ARGS \\) -print" | while read -r file; do
    SIZE=$(stat -c%s "$file" 2>/dev/null || stat -f%z "$file" 2>/dev/null)

    # 跳过太小的文件
    if [ "$SIZE" -lt "$MIN_SIZE" ]; then
        continue
    fi

    SIZE_KB=$((SIZE / 1024))
    echo "🗜️  预压缩: $file (${SIZE_KB}KB)"

    hx-cdn-compress \
        --source "$file" \
        --output "$COMPRESS_DIR" \
        --prefix "$STATIC_DIR" \
        --encoding gzip \
        --level 9

    echo ""
done

echo "✅ 预压缩完成!"
echo ""

echo "=== .gz 分片 ==="
python3 scripts/cdn_split_gzip.py
echo "✅ 分片完成!"
echo ""
echo "前端配置:"
echo "  reqByCDNAuto('/static/cdn/gzip/<m>/<file>/<file>.gz')"
echo "  splitStoragePath: 'static/cdn/all'"
echo "  mappingPrefix: '${STATIC_DIR}'"
