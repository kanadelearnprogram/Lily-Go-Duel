"""
测试代码结构
"""
import ast
import inspect

def test_model():
    """测试Model层"""
    try:
        with open('model.py', 'r', encoding='utf-8') as f:
            code = f.read()

        # 检查是否包含GoModel类
        tree = ast.parse(code)
        classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
        go_model_found = any(cls.name == 'GoModel' for cls in classes)

        # 检查关键方法
        methods = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
        required_methods = ['reset', 'get_liberties', 'remove_group', 'is_valid_move', 'place_stone', 'pass_move']

        print("Model层检查结果:")
        print(f"- GoModel类: {'PASS' if go_model_found else 'FAIL'}")
        for method in required_methods:
            found = method in methods
            print(f"- {method}方法: {'PASS' if found else 'FAIL'}")

        return go_model_found and all(m in methods for m in required_methods)
    except Exception as e:
        print(f"Model层检查失败: {e}")
        return False

def test_viewmodel():
    """测试ViewModel层"""
    try:
        with open('viewmodel.py', 'r', encoding='utf-8') as f:
            code = f.read()

        tree = ast.parse(code)
        classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
        go_view_model_found = any(cls.name == 'GoViewModel' for cls in classes)

        # 检查信号定义
        signals = [node for node in ast.walk(tree) if isinstance(node, ast.Assign)]
        signal_names = []
        for signal in signals:
            for target in signal.targets:
                if isinstance(target, ast.Name) and 'signal' in target.id:
                    signal_names.append(target.id)

        # 检查交互方法
        methods = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
        required_methods = ['on_cell_clicked', 'on_pass_clicked', 'on_restart_clicked']

        print("\nViewModel层检查结果:")
        print(f"- GoViewModel类: {'PASS' if go_view_model_found else 'FAIL'}")
        print(f"- 信号定义: {'PASS' if 'signal' in ''.join(signal_names) else 'FAIL'}")
        for method in required_methods:
            found = method in methods
            print(f"- {method}方法: {'PASS' if found else 'FAIL'}")

        return go_view_model_found and all(m in methods for m in required_methods)
    except Exception as e:
        print(f"ViewModel层检查失败: {e}")
        return False

def test_view():
    """测试View层"""
    try:
        with open('view.py', 'r', encoding='utf-8') as f:
            code = f.read()

        tree = ast.parse(code)
        classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
        go_view_found = any(cls.name == 'GoView' for cls in classes)

        # 检查PyQt相关导入
        imports = [node.names[0].name if node.names else '' for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
        qt_imports = [imp for imp in imports if imp.startswith('PyQt')]

        # 检查关键方法
        methods = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
        required_methods = ['init_ui', 'update_board', 'update_player']

        print("\nView层检查结果:")
        print(f"- GoView类: {'PASS' if go_view_found else 'FAIL'}")
        print(f"- PyQt导入: {'PASS' if qt_imports else 'FAIL'} ({len(qt_imports)}个)")
        for method in required_methods:
            found = method in methods
            print(f"- {method}方法: {'PASS' if found else 'FAIL'}")

        return go_view_found and qt_imports and all(m in methods for m in required_methods)
    except Exception as e:
        print(f"View层检查失败: {e}")
        return False

def test_main():
    """测试主程序"""
    try:
        with open('main.py', 'r', encoding='utf-8') as f:
            code = f.read()

        tree = ast.parse(code)
        functions = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
        main_found = 'main' in functions

        # 检查是否导入了必要的模块
        imports = [node.names[0].name if node.names else '' for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]

        print("\n主程序检查结果:")
        print(f"- main函数: {'PASS' if main_found else 'FAIL'}")
        print(f"- ViewModel导入: {'PASS' if 'viewmodel' in ''.join(imports) else 'FAIL'}")
        print(f"- View导入: {'PASS' if 'view' in ''.join(imports) else 'FAIL'}")

        return main_found
    except Exception as e:
        print(f"主程序检查失败: {e}")
        return False

def main():
    print("开始检查代码结构...")

    # 检查所有文件
    model_ok = test_model()
    viewmodel_ok = test_viewmodel()
    view_ok = test_view()
    main_ok = test_main()

    print("\n总体检查结果:")
    print("=" * 50)
    print(f"Model层: {'PASS' if model_ok else 'FAIL'}")
    print(f"ViewModel层: {'PASS' if viewmodel_ok else 'FAIL'}")
    print(f"View层: {'PASS' if view_ok else 'FAIL'}")
    print(f"主程序: {'PASS' if main_ok else 'FAIL'}")
    print("=" * 50)

    if all([model_ok, viewmodel_ok, view_ok, main_ok]):
        print("\nSUCCESS: All checks passed! Code structure is correct!")
    else:
        print("\nFAILURE: Some checks failed. Please check the code.")

if __name__ == "__main__":
    main()