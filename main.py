# Імпортування необхідних бібліотек
import sys
from owlready2 import *
owlready2.reasoning.JAVA_MEMORY = 4000  

# Шлях до файлу онтології
ontology_file = "dopamine_anatomy_ontology.owl"  

def main():
    # Цикл для завантаження онтології
    try:
        onto = get_ontology(ontology_file).load()
        print(f"Онтологію завантажено, base_iri: {onto.base_iri}")
    except Exception as e:
        print(f"Помилка завантаження онтології: {e}")
        sys.exit(1)

    # Аналіз онтології 
    print("\n Аналіз онтології:")

    # Всі класи та екземпляри онтології
    classes = list(onto.classes()) 
    individuals = list(onto.individuals()) 

    # Виводимо кількість класів та екземплярів
    print(f"Кількість класів: {len(classes)}")
    print(f"Кількість екземплярів: {len(individuals)}")

    # Пошук класів за властивістю locatedIn
    target_property_name = "locatedIn"
    print(f"Класи, що мають властивість '{target_property_name}':")
    found_classes = [] # Масив для збереження знайдених класів

    # Цикл for для проходження по всіх класах
    for cls in classes:
        # Вкладений цикл для перевірки всіх батьківських класів
        for parent in cls.is_a: 
            # Вкладений цикл if для перевірки наявності властивості
            if hasattr(parent, 'property'):
                # Вкладений цикл if для перевірки імені властивості
                if parent.property and parent.property.name == target_property_name:
                    found_classes.append(cls.name)
                    break
    
    print(f"{found_classes}")

    # Перевірка сумісності онтології
    print("\n Запуск різонера для перевірки сумісності...")
    # Цикл try except для обробки помилок 
    try:
        with onto:
            sync_reasoner(debug=1) 
        print("Онтологія є сумісною")
    except OwlReadyInconsistentError:
        print(" Помилка сумісності онтології")
        sys.exit(1)

    # Складна операція - аналіз складності рецепторів
    print("\n Складна операція - аналіз складності рецепторів")
    receptor_complexity = {} # Масив для збереження складності рецепторів

    # Цикл for для проходження по всіх класах
    for cls in onto.classes():
        # Перевірка, чи є Receptor у назві класу
        if "Receptor" in cls.name:
            # Обрахунок кількості обмежень
            restrictions = [r for r in cls.is_a if hasattr(r, 'property')]
            receptor_complexity[cls.name] = len(restrictions)
    
    # Сортування від найбільшого до найменшого
    sorted_receptors = sorted(receptor_complexity.items(), key=lambda x: x[1], reverse=True)
    
    # Вивід результатів
    if sorted_receptors:
        print("Рецептори за кількістю обмежень:")
        for name, count in sorted_receptors:
            print(f"  - {name}: {count} обмежень")
    else:
        print("Помилка операції")

    # Редагування онтології 
    print("\n Редагування онтології:")

    # Створення нового класу для експерименту
    with onto:
        class NewDrug(onto.BioMolecule):
            pass
        
        # Посилання на властивості та класи
        bindsTo = onto.search_one(iri="*bindsTo")
        numberOfTransmembraneRegions = onto.search_one(iri="*numberOfTransmembraneRegions")
        discoveryYear = onto.search_one(iri="*discoveryYear")
        Receptor = onto.search_one(iri="*Receptor")
        
        # Цикл if для перевірки наявності необхідних властивостей та класів
        if not (bindsTo and Receptor):
            print("Немає необхідних властивостей або класів для додавання обмежень")
            return

        # Додавання обмеження існування зв'язку з рецептором
        NewDrug.is_a.append(bindsTo.some(Receptor))
        print("Додано обмеження: 'bindsTo' some Receptor")

        # Додавання обмеження зв'язку виключно з рецепторами
        NewDrug.is_a.append(bindsTo.only(Receptor))
        print("Додано обмеження: 'bindsTo' only Receptor")

        # Встановлення мінімальної кількості зв'язків
        NewDrug.is_a.append(bindsTo.min(1, Receptor))
        print("Додано обмеження: 'bindsTo' min 1 Receptor")

        # Встановлення максимальної кількості зв'язків
        NewDrug.is_a.append(bindsTo.max(5, Receptor))
        print("Додано обмеження: 'bindsTo' max 5 Receptor")

        # Встановлення конкретного значення року відкриття
        if discoveryYear:
            NewDrug.is_a.append(discoveryYear.value(2025))
            print("Додано значення: 'discoveryYear' value 2025")

    # Повторна перевірка сумісності 
    print("\n Повторний запуск різонера для перевірки сумісності...")
    try:
        with onto:
            sync_reasoner()
        print("Відредагована онтологія є сумісною")
    except OwlReadyInconsistentError:
        print("Відредагована онтологія несумісна")
    
    # Збереження результату у новий файл
    output_file = "dopamine_updated.owl"
    onto.save(file=output_file)
    print(f"\n Оновлена онтологія збережена у файл '{output_file}'")

if __name__ == "__main__":
    main()