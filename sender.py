from telethon import TelegramClient
import asyncio
import os
import time

api_id = 20382758
api_hash = "f14ace9d4417a6408a9fd4b4a4ed6491"

channel_link = "https://t.me/+LIIzuk2GiB1jMjll"

message = f"Join my channel 👇\n{channel_link}"

sent_users = set()

def banner():
    os.system("clear")
    print("\033[1;36m")
    print(" █████╗ ██████╗ ██╗  ██╗ █████╗  ██████╗██╗  ██╗")
    print("██╔══██╗██╔══██╗██║  ██║██╔══██╗██╔════╝██║ ██╔╝")
    print("███████║██████╔╝███████║███████║██║     █████╔╝ ")
    print("██╔══██║██╔══██╗██╔══██║██╔══██║██║     ██╔═██╗ ")
    print("██║  ██║██████╔╝██║  ██║██║  ██║╚██████╗██║  ██╗")
    print("╚═╝  ╚═╝╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝")
    print("\033[1;32m")
    print("===================================")
    print("       DEVELOP BY @ABHACKERNO1")
    print("===================================\n")

def menu():
    print("1. Start Sender")
    print("0. Exit\n")

async def sender():
    async with TelegramClient("session", api_id, api_hash) as client:
        print("Login successful\n")

        dialogs = await client.get_dialogs()

        for dialog in dialogs:
            try:
                if dialog.is_user and not dialog.entity.bot:

                    if dialog.id not in sent_users:

                        await client.send_message(dialog.id, message)
                        print("Sent to:", dialog.name)

                        sent_users.add(dialog.id)

                        await asyncio.sleep(30)

            except Exception:
                print("Skip:", dialog.name)

while True:
    banner()
    menu()

    choice = input("Select option: ")

    if choice == "1":
        banner()
        print("Starting Sender...\n")
        time.sleep(2)

        asyncio.run(sender())

        input("\nPress Enter to return menu...")

    elif choice == "0":
        print("Exiting Tool...")
        break

    else:
        print("Invalid option")
        time.sleep(2)
