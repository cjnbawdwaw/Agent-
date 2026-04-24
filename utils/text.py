# 手机通讯录程序
def main():
    # 定义变量
    student_id = 6020242226
    print("=" * 40)
    print("  学号：", student_id)
    print("  手机通讯录管理系统")
    print("=" * 40)

    # 用字典存储通讯录，key=姓名，value=电话
    contacts = {}

    while True:
        print("\n===== 功能菜单 =====")
        print("1. 添加联系人")
        print("2. 查看所有联系人")
        print("3. 修改联系人电话")
        print("4. 删除联系人")
        print("0. 退出系统")
        choice = input("请输入功能编号：")

        if choice == "1":
            # 添加
            name = input("请输入联系人姓名：")
            if name in contacts:
                print("该联系人已存在！")
            else:
                phone = input("请输入联系电话：")
                contacts[name] = phone
                print("添加成功！")

        elif choice == "2":
            # 查看
            print("\n===== 联系人列表 =====")
            if not contacts:
                print("暂无联系人")
            else:
                for name, phone in contacts.items():
                    print(f"姓名：{name} \t 电话：{phone}")

        elif choice == "3":
            # 修改
            name = input("请输入要修改的联系人姓名：")
            if name in contacts:
                new_phone = input("请输入新的电话号码：")
                contacts[name] = new_phone
                print("修改成功！")
            else:
                print("该联系人不存在")

        elif choice == "4":
            # 删除
            name = input("请输入要删除的联系人姓名：")
            if name in contacts:
                del contacts[name]
                print("删除成功！")
            else:
                print("该联系人不存在")

        elif choice == "0":
            print("退出通讯录系统，再见！")
            break

        else:
            print("输入有误，请重新输入")


if __name__ == "__main__":
    main()