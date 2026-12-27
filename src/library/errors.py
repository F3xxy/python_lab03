class CatalogError(Exception):
    """Базовое исключение каталога"""
    pass

class InvalidBookError(CatalogError):
    """Некорректные данные книги"""
    pass

class DuplicateIDError(CatalogError):
    """Дубликат ID"""
    pass 

class AbsenceIDError(CatalogError):
    """Отсутствие ID в каталоге книг"""
    pass

class UnsupportedVersionError(CatalogError):
    """Неподдерживаемая версия формата"""
    pass

class CorruptedFileError(CatalogError):
    """Повреждённый файл"""
    pass