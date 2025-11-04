# backend/core/data/loader.py
# #region インポート
import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Any, List

from jsonschema import validate, RefResolver
from jsonschema.exceptions import ValidationError

# #endregion

# #region スキーマローダーとリゾルバ
class SchemaLoader:
    """
    スキーマファイルを読み込み、ローカルでの$ref解決をサポートするクラス。
    """
    def __init__(self, schema_dir: Path):
        self.schema_dir = schema_dir
        self.schemas: Dict[str, Any] = self._load_all_schemas()
        self.resolver = RefResolver(
            base_uri=f'{self.schema_dir.resolve().as_uri()}/',
            referrer=True,
            store=self.schemas
        )

    def _load_all_schemas(self) -> Dict[str, Any]:
        """指定されたディレクトリからすべてのスキーマを読み込む。"""
        loaded_schemas: Dict[str, Any] = {}
        for schema_path in self.schema_dir.glob('*.schema.json'):
            with open(schema_path, 'r', encoding='utf-8') as f:
                schema_data = json.load(f)
                schema_id = schema_data.get('$id')
                if schema_id:
                    loaded_schemas[schema_id] = schema_data
        return loaded_schemas

    def get_schema(self, schema_name: str) -> Any:
        """スキーマ名に対応するスキーマデータを返す。"""
        # INFO: ファイル名からスキーマIDを推測する。
        # 例: 'species.json' -> '.../species.schema.json'
        schema_id_to_find = next(
            (id for id in self.schemas if schema_name.replace('.json', '.schema.json') in id), None
        )
        if schema_id_to_find:
            return self.schemas.get(schema_id_to_find)
        return None

# #endregion

# #region バリデーション実行関数
def validate_catalogs(catalog_dir: Path, schema_dir: Path) -> bool:
    """
    カタログディレクトリ内のすべてのJSONファイルを検証する。
    """
    print(f"--- データ検証開始 ---")
    print(f"カタログディレクトリ: {catalog_dir}")
    print(f"スキーマディレクトリ: {schema_dir}\n")

    if not catalog_dir.is_dir() or not schema_dir.is_dir():
        print("エラー: 指定されたカタログまたはスキーマのディレクトリが見つかりませぬ。", file=sys.stderr)
        return False

    try:
        schema_loader = SchemaLoader(schema_dir)
    except Exception as e:
        print(f"エラー: スキーマの読み込み中に問題が発生しました: {e}", file=sys.stderr)
        return False

    all_valid = True
    error_files: List[str] = []

    catalog_files = list(catalog_dir.glob('*.json'))
    if not catalog_files:
        print("警告: 検証対象のカタログファイルが見つかりませんでした。")
        return True # ファイルがないのでエラーではない

    for catalog_path in catalog_files:
        print(f"[{catalog_path.name}] を検証中...")
        try:
            with open(catalog_path, 'r', encoding='utf-8') as f:
                catalog_data = json.load(f)

            schema = schema_loader.get_schema(catalog_path.name)

            if not schema:
                print(f"  ❌ エラー: 対応するスキーマ '{catalog_path.stem}.schema.json' が見つかりませんでした。")
                all_valid = False
                error_files.append(catalog_path.name)
                continue

            # NOTE: ここでリゾルバを渡すことで、スキーマ間の$refが解決される
            validate(instance=catalog_data, schema=schema, resolver=schema_loader.resolver)
            print(f"  ✅ OK: スキーマ検証に成功しました。")

        except ValidationError as e:
            print(f"  ❌ エラー: スキーマ検証に失敗しました。")
            print(f"    場所: {'.'.join(map(str, e.path)) or 'ルート'}")
            print(f"    内容: {e.message}")
            all_valid = False
            error_files.append(catalog_path.name)
        except json.JSONDecodeError:
            print(f"  ❌ エラー: JSONファイルとして不正な形式です。")
            all_valid = False
            error_files.append(catalog_path.name)
        except Exception as e:
            print(f"  ❌ 予期せぬエラー: {e}")
            all_valid = False
            error_files.append(catalog_path.name)
        
        print("-" * 20)


    print("\n--- 検証結果 ---")
    if all_valid:
        print("🎉 全てのカタログファイルがスキーマ検証を正常に通過しました！")
    else:
        print(f"🚨 {len(error_files)}個のファイルで検証エラーが検出されました: {', '.join(error_files)}")

    return all_valid

# #endregion

# #region CLIエントリーポイント
if __name__ == '__main__':
    # NOTE: `python -m backend.core.data.loader validate ...` で実行するための設定
    parser = argparse.ArgumentParser(description="FuturumAIのカタログデータをスキーマで検証するCLIツール。")
    subparsers = parser.add_subparsers(dest='command', required=True)

    validate_parser = subparsers.add_parser('validate', help='カタログファイルを検証する')
    validate_parser.add_argument('catalog_dir', type=str, help='カタログファイルが格納されているディレクトリのパス (例: ./data/catalog)')
    validate_parser.add_argument('schema_dir', type=str, help='スキーマファイルが格納されているディレクトリのパス (例: ./data/schemas)')

    args = parser.parse_args()

    if args.command == 'validate':
        catalog_path = Path(args.catalog_dir)
        schema_path = Path(args.schema_dir)
        
        if not validate_catalogs(catalog_path, schema_path):
            sys.exit(1) # エラーがあった場合は終了コード1で終了
    
    sys.exit(0)
# #endregion