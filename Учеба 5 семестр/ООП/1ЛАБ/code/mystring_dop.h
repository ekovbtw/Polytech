#ifndef _MYSTRING_H_
#define _MYSTRING_H_

#include <iosfwd>
#include <ostream>
#include <string>
// ДОП Ахо — Корасик: типы для образцов и результатов
#include <vector>
// КОНЕЦ ДОП
// ДОП Исключение MyStringConversionError и заголовки для преобразований
#include <stdexcept>
#include <cstddef>

class MyStringConversionError : public std::runtime_error {
public:
    using std::runtime_error::runtime_error;
};
// КОНЕЦ ДОП


class MyString {
public:
    static constexpr int cNotFound = -1;

    // Constructors and destructor
    MyString();
    MyString(const char* str);
    MyString(const std::string& str);
    MyString(const MyString& other);
    // ДОП Конструктор перемещения MyString(MyString&&)
    MyString(MyString&& other) noexcept;
    // КОНЕЦ ДОП
    MyString(const char* str, int count);
    MyString(const std::string& str, int count);
    MyString(const MyString& other, int count);
    MyString(int count, char ch);
    // ДОП Числовые конструкторы MyString(int) и MyString(double)
    explicit MyString(int value);
    explicit MyString(double value);
    // КОНЕЦ ДОП
    ~MyString();

    // Assignment
    MyString& operator=(const char* str);
    MyString& operator=(const std::string& str);
    MyString& operator=(const MyString& other);
    // ДОП Присваивание перемещением operator=(MyString&&)
    MyString& operator=(MyString&& other) noexcept;
    // КОНЕЦ ДОП
    MyString& operator=(char ch);

    // Getters
    const char* c_str() const;
    int size() const;
    int capacity() const;
    bool empty() const;
    // ДОП to_int() и to_float() — преобразование строки в число
    int to_int() const;
    float to_float() const;
    // КОНЕЦ ДОП

    // Clearing and memory
    void clear();
    void shrink_to_fit();

    // Insertion
    void insert(int index, int count, char ch);
    void insert(int index, const char* str);
    void insert(int index, const std::string& str);
    void insert(int index, const MyString& str);
    void insert(int index, const char* str, int count);
    void insert(int index, const std::string& str, int count);
    void insert(int index, const MyString& str, int count);
    void insert(int index, const char* str, int source_index, int count);
    void insert(int index, const std::string& str, int source_index, int count);
    void insert(int index, const MyString& str, int source_index, int count);

    // Appending
    void append(int count, char ch);
    void append(const char* str);
    void append(const std::string& str);
    void append(const MyString& str);
    void append(const char* str, int count);
    void append(const std::string& str, int count);
    void append(const MyString& str, int count);
    void append(const char* str, int source_index, int count);
    void append(const std::string& str, int source_index, int count);
    void append(const MyString& str, int source_index, int count);

    // Erasing
    void erase(int index, int count);

    // Replacement
    void replace(int index, int count, const char* str);
    void replace(int index, int count, const std::string& str);
    void replace(int index, int count, const MyString& str);
    void replace(int index, int count, const char* str, int source_count);
    void replace(int index, int count, const std::string& str, int source_count);
    void replace(int index, int count, const MyString& str, int source_count);
    void replace(int index, int count, const char* str, int source_index, int source_count);
    void replace(int index, int count, const std::string& str, int source_index, int source_count);
    void replace(int index, int count, const MyString& str, int source_index, int source_count);

    // Substrings
    MyString substr(int index) const;
    MyString substr(int index, int count) const;

    // Concatenation
    MyString operator+(const char* str) const;
    MyString operator+(const std::string& str) const;
    MyString operator+(const MyString& other) const;
    MyString& operator+=(const char* str);
    MyString& operator+=(const std::string& str);
    MyString& operator+=(const MyString& other);

    // Element access
    char& operator[](int index);
    // ДОП at() — доступ к символу с возможностью изменения
    char& at (int index);
    // КОНЕЦ ДОП
    const char& operator[](int index) const;
    // ДОП at() const — доступ к символу для константной строки
    const char& at(int index) const;
    // КОНЕЦ ДОП

    // Comparison
    int compare(const MyString& other) const;
    bool operator==(const MyString& other) const;
    bool operator!=(const MyString& other) const;
    bool operator<(const MyString& other) const;
    bool operator<=(const MyString& other) const;
    bool operator>(const MyString& other) const;
    bool operator>=(const MyString& other) const;

    // Search
    int find(const char* str, int index = 0) const;
    int find(const std::string& str, int index = 0) const;
    int find(const MyString& str, int index = 0) const;

    // ДОП Ахо — Корасик: поиск нескольких образцов
    // Для каждого образца возвращает все начальные позиции в байтах, включая перекрытия.
    // Пустой образец совпадает в каждой позиции от index до size() включительно.
    std::vector<std::vector<int>> find(const std::vector<std::string>& patterns,
                                      int index = 0) const;
    // КОНЕЦ ДОП

private:
    char* data_;     // pointer to null-terminated buffer
    int size_;       // number of characters, excluding '\0'
    int capacity_;   // allocated memory size, including '\0'

    static int checked_length(const char* str);
    void check_index(int index) const;
    void reallocate(int new_capacity);
    void ensure_capacity(int new_size);
    char* make_gap(int index, int count, int length);
    void replace_impl(int index, int count, const char* source, int source_length);
    void replace_part(int index, int count, const char* source, int source_length,
                      int source_index, int source_count);
    void replace_fill(int index, int count, int fill_count, char ch);
    int find_impl(const char* str, int length, int index) const;
    // ДОП FormatDouble() и CheckConversionEnd() — вспомогательные методы преобразования
    static std::string FormatDouble(double value);
    static void CheckConversionEnd(std::size_t position, std::size_t length, const char* message);
    // КОНЕЦ ДОП
};

std::ostream& operator<<(std::ostream& stream, const MyString& str);
// ДОП Файловый ввод и вывод через operator>> и operator<<
std::ofstream& operator<<(std::ofstream& stream, const MyString& str);
std::ifstream& operator>>(std::ifstream& stream, MyString& str);
// КОНЕЦ ДОП

#endif // _MYSTRING_H_
