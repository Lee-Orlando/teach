# 简单测试脚本，直接验证HTML结构是否符合要求

def test_admin_navigation_html():
    print("开始测试管理员导航HTML结构...")
    
    # 定义预期的HTML结构
    expected_html = '<li class="nav-item"><a class="nav-link" href="http://localhost:8000/administrator/dashboard/">管理员中心</a></li>'
    
    # 直接从文件中读取修改后的代码部分进行验证
    try:
        with open('d:/DjangoProject1/templates/courses/base.html', 'r', encoding='utf-8') as f:
            content = f.read()
            
            # 检查文件中是否包含预期的HTML结构
            if expected_html in content:
                print("\n测试成功! 管理员导航代码已正确合并li和a标签，并设置了正确的URL。")
                print("\n找到的HTML结构:")
                print(expected_html)
                return True
            else:
                print("\n测试失败! 文件中未找到预期的HTML结构。")
                print("\n预期的HTML结构:")
                print(expected_html)
                return False
    except Exception as e:
        print(f"\n读取文件时出错: {e}")
        return False

if __name__ == "__main__":
    success = test_admin_navigation_html()
    # 根据测试结果设置退出码
    exit(0 if success else 1)
