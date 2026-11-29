"use strict";
const PRODUCTS = [
  {
    "id": 1,
    "name": "PlayStation 5 Pro",
    "cat": "Консоли",
    "price": 79990,
    "sub": "SSD 2 ТБ · Digital Edition",
    "source": "https://www.playstation.com/en-us/ps5/ps5-pro/",
    "desc": "Улучшенная версия PS5 с повышенной производительностью графики, технологией PSSR и поддержкой трассировки лучей. Встроенный SSD на 2 ТБ. Дисковод приобретается отдельно.",
    "type": "consoles",
    "platform": "PlayStation",
    "images": [
      "assets/images/products/ps5-pro-front.webp",
      "assets/images/products/ps5-pro-detail.webp"
    ],
    "available": true,
    "sale": false,
    "new": true,
    "old": null,
    "specs": {
      "Платформа": "PlayStation",
      "Модель / формат": "SSD 2 ТБ · Digital Edition",
      "Наличие": "В наличии"
    },
    "package": "Комплектацию и регион поставки уточните у нас."
  },
  {
    "id": 2,
    "name": "PlayStation 5 Slim",
    "cat": "Консоли",
    "price": 49990,
    "sub": "SSD 1 ТБ · с дисководом",
    "source": "https://www.playstation.com/en-us/ps5/",
    "desc": "Компактная модель PS5 с дисководом Ultra HD Blu-ray, SSD на 1 ТБ и поддержкой игр в 4K. В комплекте беспроводной контроллер DualSense.",
    "type": "consoles",
    "platform": "PlayStation",
    "images": [
      "assets/images/products/ps5-slim-vertical.webp",
      "assets/images/products/ps5-slim-horizontal.webp"
    ],
    "available": true,
    "sale": true,
    "new": false,
    "old": 52990,
    "specs": {
      "Платформа": "PlayStation",
      "Модель / формат": "SSD 1 ТБ · с дисководом",
      "Наличие": "В наличии"
    },
    "package": "Комплектацию и регион поставки уточните у нас."
  },
  {
    "id": 3,
    "name": "Steam Deck OLED",
    "cat": "Консоли",
    "price": 64990,
    "sub": "512 ГБ · OLED 7,4″",
    "source": "https://www.steamdeck.com/en/oled",
    "desc": "Портативный игровой ПК Valve с HDR OLED-экраном 1280 × 800, частотой до 90 Гц и SSD 512 ГБ. Поддерживает библиотеку совместимых игр Steam.",
    "type": "consoles",
    "platform": "Steam",
    "images": [
      "assets/images/products/steam-deck-oled-front.webp",
      "assets/images/products/steam-deck-oled-detail.webp"
    ],
    "available": true,
    "sale": false,
    "new": false,
    "old": null,
    "specs": {
      "Платформа": "Steam",
      "Модель / формат": "512 ГБ · OLED 7,4″",
      "Наличие": "В наличии"
    },
    "package": "Комплектацию и регион поставки уточните у нас."
  },
  {
    "id": 4,
    "name": "Nintendo Switch 2",
    "cat": "Консоли",
    "price": 49990,
    "sub": "256 ГБ · Joy-Con 2",
    "source": "https://www.nintendo.com/us/gaming-systems/switch-2/",
    "desc": "Гибридная консоль с 7,9-дюймовым LCD-экраном, 256 ГБ встроенной памяти и магнитными контроллерами Joy-Con 2. Поддерживает портативную игру и подключение к телевизору.",
    "type": "consoles",
    "platform": "Nintendo",
    "images": [
      "assets/images/products/nintendo-switch-2-front.webp",
      "assets/images/products/nintendo-switch-2-detail.webp"
    ],
    "available": true,
    "sale": false,
    "new": true,
    "old": null,
    "specs": {
      "Платформа": "Nintendo",
      "Модель / формат": "256 ГБ · Joy-Con 2",
      "Наличие": "В наличии"
    },
    "package": "Комплектацию и регион поставки уточните у нас."
  },
  {
    "id": 5,
    "name": "DualSense White",
    "cat": "Аксессуары",
    "price": 6990,
    "sub": "Беспроводной геймпад",
    "source": "https://www.playstation.com/en-us/accessories/dualsense-wireless-controller/",
    "desc": "Контроллер PS5 с тактильной отдачей, адаптивными курками, сенсорной панелью и встроенным микрофоном. Белый корпус.",
    "type": "controllers",
    "platform": "PlayStation",
    "images": [
      "assets/images/products/dualsense-white-front.webp",
      "assets/images/products/dualsense-white-detail.webp"
    ],
    "available": true,
    "sale": true,
    "new": false,
    "old": 7990,
    "specs": {
      "Платформа": "PlayStation",
      "Модель / формат": "Беспроводной геймпад",
      "Наличие": "В наличии"
    },
    "package": "Комплектацию и регион поставки уточните у нас."
  },
  {
    "id": 6,
    "name": "DualSense Edge",
    "cat": "Аксессуары",
    "price": 17990,
    "sub": "Настраиваемый геймпад",
    "source": "https://www.playstation.com/en-us/accessories/dualsense-edge-wireless-controller/",
    "desc": "Контроллер с настраиваемыми профилями управления, сменными накладками стиков и задними кнопками. Позволяет регулировать ход курков.",
    "type": "controllers",
    "platform": "PlayStation",
    "images": [
      "assets/images/products/dualsense-edge-front.webp",
      "assets/images/products/dualsense-edge-detail.webp"
    ],
    "available": true,
    "sale": false,
    "new": false,
    "old": null,
    "specs": {
      "Платформа": "PlayStation",
      "Модель / формат": "Настраиваемый геймпад",
      "Наличие": "В наличии"
    },
    "package": "Комплектацию и регион поставки уточните у нас."
  },
  {
    "id": 7,
    "name": "PlayStation Portal",
    "cat": "Аксессуары",
    "price": 24990,
    "sub": "Удалённая игра · 8″",
    "source": "https://www.playstation.com/en-us/accessories/playstation-portal-remote-player/",
    "desc": "Устройство для удалённой игры на PS5 по Wi-Fi. Оснащено 8-дюймовым LCD-экраном Full HD и элементами управления DualSense.",
    "type": "accessories",
    "platform": "PlayStation",
    "images": [
      "assets/images/products/playstation-portal-front.webp",
      "assets/images/products/playstation-portal-detail.webp"
    ],
    "available": false,
    "sale": false,
    "new": false,
    "old": null,
    "specs": {
      "Платформа": "PlayStation",
      "Модель / формат": "Удалённая игра · 8″",
      "Наличие": "Под заказ"
    },
    "package": "Комплектацию и регион поставки уточните у нас."
  },
  {
    "id": 8,
    "name": "Gran Turismo 7",
    "cat": "Игры",
    "price": 4490,
    "sub": "PS5 · Диск",
    "source": "https://www.playstation.com/en-us/games/gran-turismo-7/",
    "desc": "Автосимулятор Polyphony Digital с коллекцией автомобилей, трассами и настройками машин. Версия для PlayStation 5 на диске.",
    "type": "games",
    "platform": "PlayStation",
    "images": [
      "assets/images/products/gran-turismo-7-front.webp",
      "assets/images/products/gran-turismo-7-detail.webp"
    ],
    "available": true,
    "sale": true,
    "new": false,
    "old": 5490,
    "specs": {
      "Платформа": "PlayStation",
      "Модель / формат": "PS5 · Диск",
      "Наличие": "В наличии"
    },
    "package": "Комплектацию и регион поставки уточните у нас."
  },
  {
    "id": 9,
    "name": "Marvel’s Spider-Man 2",
    "cat": "Игры",
    "price": 5490,
    "sub": "PS5 · Диск",
    "source": "https://www.playstation.com/en-us/games/marvels-spider-man-2/",
    "desc": "Приключенческий экшен Insomniac Games. Играй за Питера Паркера и Майлза Моралеса, исследуя открытый мир Нью-Йорка и сражаясь с противниками.",
    "type": "games",
    "platform": "PlayStation",
    "images": [
      "assets/images/products/spider-man-2-front.webp",
      "assets/images/products/spider-man-2-detail.webp"
    ],
    "available": true,
    "sale": false,
    "new": false,
    "old": null,
    "specs": {
      "Платформа": "PlayStation",
      "Модель / формат": "PS5 · Диск",
      "Наличие": "В наличии"
    },
    "package": "Комплектацию и регион поставки уточните у нас."
  },
  {
    "id": 10,
    "name": "Mario Kart 8 Deluxe",
    "cat": "Игры",
    "price": 4990,
    "sub": "Nintendo Switch · Картридж",
    "source": "https://www.nintendo.com/us/store/products/mario-kart-8-deluxe-switch/",
    "desc": "Гонки с персонажами вселенной Mario, разнообразными трассами и локальным или сетевым мультиплеером. Версия для Nintendo Switch.",
    "type": "games",
    "platform": "Nintendo",
    "images": [
      "assets/images/products/mario-kart-8-deluxe-front.webp",
      "assets/images/products/mario-kart-8-deluxe-detail.webp"
    ],
    "available": true,
    "sale": false,
    "new": false,
    "old": null,
    "specs": {
      "Платформа": "Nintendo",
      "Модель / формат": "Nintendo Switch · Картридж",
      "Наличие": "В наличии"
    },
    "package": "Комплектацию и регион поставки уточните у нас."
  }
];
