# SillyTavern PNG 角色卡提取指南

## 原理

SillyTavern 的角色卡图片（PNG）将角色 JSON 数据**嵌入在 PNG 文件的 tEXt 块**中：

| 关键字 | 说明 | 格式 |
|--------|------|------|
| `chara` | V2 兼容格式（所有版本通用） | base64 编码的 JSON |
| `ccv3` | V3 规格（含 `create_date` 字段） | base64 编码的 JSON |

数据编码方式：**base64 → JSON**（不是明文 JSON）

## 提取工具

Skill 附带的 `scripts/extract_card.py` 脚本可完成提取：

### 单个 PNG 提取

```bash
python3 extract_card.py path/to/card.png
# → 输出 path/to/card.json
```

### 批量提取

```bash
python3 extract_card.py path/to/dir/
# → 提取目录下所有 PNG 文件
```

### 查看内容（不写文件）

```bash
python3 extract_card.py path/to/card.png --dump | python3 -m json.tool
```

### 指定输出路径

```bash
python3 extract_card.py path/to/card.png -o output.json
```

## 手动提取（Python）

```python
import struct, json, base64

path = 'card.png'
with open(path, 'rb') as f:
    f.read(8)  # PNG signature
    while True:
        chunk_len = struct.unpack('>I', f.read(4))[0]
        chunk_type = f.read(4)
        chunk_data = f.read(chunk_len)
        f.read(4)  # CRC
        if chunk_type == b'tEXt':
            null_pos = chunk_data.index(0)
            keyword = chunk_data[:null_pos].decode('latin-1')
            text = chunk_data[null_pos+1:].decode('latin-1')
            if keyword in ('chara', 'ccv3'):
                data = json.loads(base64.b64decode(text))
                print(f"Card: {data.get('name')}")
                break
        elif chunk_type == b'IEND':
            break
```

## 与其他工具的互操作

| 工具 | 说明 |
|------|------|
| [CCEditor](https://github.com/lenML/CCEditor) | 在线编辑角色卡，可导入/导出 |
| [chub.ai](https://chub.ai/) | 社区角色卡市场，下载为 PNG |
| SillyTavern 导入 | 直接拖入 PNG 即可自动解析 |

## 注意事项

- 部分 PNG 同时包含 `chara` 和 `ccv3` 两个块，内容基本一致
- `ccv3` 块多一个 `create_date` 字段
- 个别老旧卡片可能使用 `iTXt` 块（国际文本），压缩标志为 0
- 提取后建议用 `python3 -c "import json; json.load(open('card.json'))"` 验证 JSON 完整性
