#include "mystring_dop.h"

#include <cstring>
// ДОП Заголовок для файловых потоков
#include <fstream>
// КОНЕЦ ДОП
#include <stdexcept>
// ДОП Заголовки для форматирования double и проверки длины строки
#include <sstream>
#include <limits>
// КОНЕЦ ДОП

// ДОП Ахо — Корасик: очередь для обхода дерева и таблица переходов
#include <queue>
#include <unordered_map>
// КОНЕЦ ДОП

// ---------- Constructors and destructor ----------

MyString::MyString() : data_(nullptr), size_(0), capacity_(0) {
}

MyString::MyString(const char* str) : MyString() {
    append(str);
}

MyString::MyString(const std::string& str) : MyString() {
    append(str);
}

MyString::MyString(const MyString& other) : MyString() {
    append(other);
}

MyString::MyString(const char* str, int count) : MyString() {
    append(str, count);
}

MyString::MyString(const std::string& str, int count) : MyString() {
    append(str, count);
}

// ДОП Числовые конструкторы MyString(int) и MyString(double)
MyString::MyString(int value) : MyString(std::to_string(value)) {   
}

MyString::MyString(double value) : MyString(FormatDouble(value)) {
}
// КОНЕЦ ДОП

MyString::MyString(const MyString& other, int count) : MyString() {
    append(other, count);
}

// ДОП Конструктор перемещения MyString(MyString&&)
MyString::MyString(MyString&& other) noexcept : data_(other.data_), size_(other.size_), capacity_(other.capacity_) {
    other.data_ = nullptr;
    other.size_ = 0;
    other.capacity_ = 0;
}
// КОНЕЦ ДОП

MyString::MyString(int count, char ch) : MyString() {
    append(count, ch);
}

MyString::~MyString() {
    delete[] data_;
}

// ---------- Assignment ----------

MyString& MyString::operator=(const char* str) {
    replace(0, size_, str);
    return *this;
}

MyString& MyString::operator=(const std::string& str) {
    replace(0, size_, str);
    return *this;
}

MyString& MyString::operator=(const MyString& other) {
    if (this != &other) {
        replace(0, size_, other);
    }
    return *this;
}

// ДОП Присваивание перемещением operator=(MyString&&)
MyString& MyString::operator=(MyString&& other) noexcept {
    if (this != &other) {
        delete[] data_;
        data_ = other.data_;
        size_ = other.size_;
        capacity_ = other.capacity_;
        other.data_ = nullptr;
        other.size_ = 0;
        other.capacity_ = 0;
    }
    return *this;
}
// КОНЕЦ ДОП

MyString& MyString::operator=(char ch) {
    replace_fill(0, size_, 1, ch);
    return *this;
}

// ---------- Getters ----------

const char* MyString::c_str() const {
    if (data_ == nullptr) {
        return "";
    }
    return data_;
}

int MyString::size() const {
    return size_;
}

int MyString::capacity() const {
    return capacity_;
}

bool MyString::empty() const {
    return size_ == 0;
}


// ДОП to_int() и to_float() — преобразование строки в число
int MyString::to_int() const {
    try {
        std::string str(c_str(), size_);
        std::size_t position = 0;
        int value = std::stoi(str, &position);
        CheckConversionEnd(position, str.size(), "MyString: invalid integer conversion");
        return value;
    }
    catch (const std::invalid_argument&) {
        throw MyStringConversionError("MyString: invalid integer conversion");
    }
    catch (const std::out_of_range&) {
        throw MyStringConversionError("MyString: integer conversion out of range");
    }
}

float MyString::to_float() const {
    try {
        std::string str(c_str(), size_);
        std::size_t position = 0;
        float value = std::stof(str, &position);
        CheckConversionEnd(position, str.size(), "MyString: invalid float conversion");
        return value;
    }
    catch (const std::invalid_argument&) {
        throw MyStringConversionError("MyString: invalid float conversion");
    }
    catch (const std::out_of_range&) {
        throw MyStringConversionError("MyString: float conversion out of range");
    }
}
// КОНЕЦ ДОП

// ---------- Clearing and memory ----------

void MyString::clear() {
    erase(0, size_);
}

void MyString::shrink_to_fit() {
    if (size_ == 0) {
        delete[] data_;
        data_ = nullptr;
        capacity_ = 0;
        return;
    }
    if (capacity_ > size_ + 1) {
        reallocate(size_ + 1);
    }
}

// ---------- Insertion ----------

void MyString::insert(int index, int count, char ch) {
    replace_fill(index, 0, count, ch);
}

void MyString::insert(int index, const char* str) {
    replace(index, 0, str);
}

void MyString::insert(int index, const std::string& str) {
    replace(index, 0, str);
}

void MyString::insert(int index, const MyString& str) {
    replace(index, 0, str);
}

void MyString::insert(int index, const char* str, int count) {
    replace(index, 0, str, count);
}

void MyString::insert(int index, const std::string& str, int count) {
    replace(index, 0, str, count);
}

void MyString::insert(int index, const MyString& str, int count) {
    replace(index, 0, str, count);
}

void MyString::insert(int index, const char* str, int source_index, int count) {
    replace(index, 0, str, source_index, count);
}

void MyString::insert(int index, const std::string& str, int source_index, int count) {
    replace(index, 0, str, source_index, count);
}

void MyString::insert(int index, const MyString& str, int source_index, int count) {
    replace(index, 0, str, source_index, count);
}

// ---------- Appending ----------

void MyString::append(int count, char ch) {
    insert(size_, count, ch);
}

void MyString::append(const char* str) {
    insert(size_, str);
}

void MyString::append(const std::string& str) {
    insert(size_, str);
}

void MyString::append(const MyString& str) {
    insert(size_, str);
}

void MyString::append(const char* str, int count) {
    insert(size_, str, count);
}

void MyString::append(const std::string& str, int count) {
    insert(size_, str, count);
}

void MyString::append(const MyString& str, int count) {
    insert(size_, str, count);
}

void MyString::append(const char* str, int source_index, int count) {
    insert(size_, str, source_index, count);
}

void MyString::append(const std::string& str, int source_index, int count) {
    insert(size_, str, source_index, count);
}

void MyString::append(const MyString& str, int source_index, int count) {
    insert(size_, str, source_index, count);
}

// ---------- Erasing ----------

void MyString::erase(int index, int count) {
    make_gap(index, count, 0);
}

// ---------- Replacement ----------

void MyString::replace(int index, int count, const char* str) {
    replace_impl(index, count, str, checked_length(str));
}

void MyString::replace(int index, int count, const std::string& str) {
    replace_impl(index, count, str.c_str(), static_cast<int>(str.size()));
}

void MyString::replace(int index, int count, const MyString& str) {
    replace_impl(index, count, str.c_str(), str.size());
}

void MyString::replace(int index, int count, const char* str, int source_count) {
    replace_part(index, count, str, checked_length(str), 0, source_count);
}

void MyString::replace(int index, int count, const std::string& str, int source_count) {
    replace_part(index, count, str.c_str(), static_cast<int>(str.size()), 0, source_count);
}

void MyString::replace(int index, int count, const MyString& str, int source_count) {
    replace_part(index, count, str.c_str(), str.size(), 0, source_count);
}

void MyString::replace(int index, int count, const char* str, int source_index, int source_count) {
    replace_part(index, count, str, checked_length(str), source_index, source_count);
}

void MyString::replace(int index, int count, const std::string& str, int source_index,
                       int source_count) {
    replace_part(index, count, str.c_str(), static_cast<int>(str.size()), source_index,
                 source_count);
}

void MyString::replace(int index, int count, const MyString& str, int source_index,
                       int source_count) {
    replace_part(index, count, str.c_str(), str.size(), source_index, source_count);
}

// ---------- Substrings ----------

MyString MyString::substr(int index) const {
    return substr(index, size_ - index);
}

MyString MyString::substr(int index, int count) const {
    MyString result;
    result.replace_part(0, 0, c_str(), size_, index, count);
    return result;
}

// ---------- Concatenation ----------

MyString MyString::operator+(const char* str) const {
    MyString result(*this);
    result += str;
    return result;
}

MyString MyString::operator+(const std::string& str) const {
    MyString result(*this);
    result += str;
    return result;
}

MyString MyString::operator+(const MyString& other) const {
    MyString result(*this);
    result += other;
    return result;
}

MyString& MyString::operator+=(const char* str) {
    append(str);
    return *this;
}

MyString& MyString::operator+=(const std::string& str) {
    append(str);
    return *this;
}

MyString& MyString::operator+=(const MyString& other) {
    append(other);
    return *this;
}

// ---------- Element access ----------

char& MyString::operator[](int index) {
    check_index(index);
    return data_[index];
}

const char& MyString::operator[](int index) const {
    check_index(index);
    return data_[index];
}

// ДОП at() — доступ к символу с проверкой границ
char& MyString::at(int index) {
    return operator[](index);
}

const char& MyString::at(int index) const {
    return operator[](index);
}
// КОНЕЦ ДОП
// ---------- Comparison ----------

int MyString::compare(const MyString& other) const {
    int common_length = size_ < other.size_ ? size_ : other.size_;
    int result = std::memcmp(c_str(), other.c_str(), common_length);
    if (result == 0) {
        result = size_ - other.size_;
    }
    if (result < 0) {
        return -1;
    }
    if (result > 0) {
        return 1;
    }
    return 0;
}

bool MyString::operator==(const MyString& other) const {
    return compare(other) == 0;
}

bool MyString::operator!=(const MyString& other) const {
    return compare(other) != 0;
}

bool MyString::operator<(const MyString& other) const {
    return compare(other) < 0;
}

bool MyString::operator<=(const MyString& other) const {
    return compare(other) <= 0;
}

bool MyString::operator>(const MyString& other) const {
    return compare(other) > 0;
}

bool MyString::operator>=(const MyString& other) const {
    return compare(other) >= 0;
}

// ---------- Search ----------

int MyString::find(const char* str, int index) const {
    return find_impl(str, checked_length(str), index);
}

int MyString::find(const std::string& str, int index) const {
    return find_impl(str.c_str(), static_cast<int>(str.size()), index);
}

int MyString::find(const MyString& str, int index) const {
    return find_impl(str.c_str(), str.size(), index);
}

// ДОП Ахо — Корасик: построение автомата и поиск за один проход по строке
std::vector<std::vector<int>> MyString::find(const std::vector<std::string>& patterns,
                                             int index) const {
    if (index < 0) {
        throw std::out_of_range("MyString: index out of range");
    }
    std::vector<std::vector<int>> matches(patterns.size());
    if (index > size_) {
        return matches;
    }

    struct Node {
        std::unordered_map<unsigned char, std::size_t> edges;
        std::size_t suffix = 0;
        std::size_t output = 0;
        std::vector<std::size_t> pattern_ids;
    };
    std::vector<Node> nodes(1);

    // Строим дерево префиксов. Одинаковые образцы сохраняют отдельные номера.
    for (std::size_t id = 0; id < patterns.size(); ++id) {
        const auto& pattern = patterns[id];
        if (pattern.empty()) {
            for (int position = index; position < size_; ++position) {
                matches[id].push_back(position);
            }
            matches[id].push_back(size_);
            continue;
        }
        if (pattern.size() > static_cast<std::size_t>(size_ - index)) {
            continue;
        }

        std::size_t state = 0;
        for (unsigned char byte : pattern) {
            const auto edge = nodes[state].edges.emplace(byte, nodes.size());
            state = edge.first->second;
            if (edge.second) {
                nodes.emplace_back();
            }
        }
        nodes[state].pattern_ids.push_back(id);
    }
    if (nodes.size() == 1) {
        return matches;
    }

    const auto advance = [&nodes](std::size_t state, unsigned char byte) {
        for (;;) {
            const auto edge = nodes[state].edges.find(byte);
            if (edge != nodes[state].edges.end()) {
                return edge->second;
            }
            if (state == 0) {
                return state;
            }
            state = nodes[state].suffix;
        }
    };

    // Суффиксная ссылка ведёт к самому длинному подходящему суффиксу,
    // а ссылка output — к ближайшему суффиксу, который завершает образец.
    std::queue<std::size_t> pending;
    for (const auto& edge : nodes[0].edges) {
        pending.push(edge.second);
    }
    while (!pending.empty()) {
        const std::size_t state = pending.front();
        pending.pop();
        for (const auto& edge : nodes[state].edges) {
            const std::size_t child = edge.second;
            const std::size_t suffix = advance(nodes[state].suffix, edge.first);
            nodes[child].suffix = suffix;
            nodes[child].output = nodes[suffix].pattern_ids.empty() ? nodes[suffix].output : suffix;
            pending.push(child);
        }
    }

    std::size_t state = 0;
    for (int position = index; position < size_; ++position) {
        state = advance(state, static_cast<unsigned char>(data_[position]));
        for (std::size_t terminal = state; terminal != 0; terminal = nodes[terminal].output) {
            for (std::size_t id : nodes[terminal].pattern_ids) {
                matches[id].push_back(position + 1 - static_cast<int>(patterns[id].size()));
            }
        }
    }
    return matches;
}
// КОНЕЦ ДОП

// ---------- Private helpers ----------

int MyString::checked_length(const char* str) {
    if (str == nullptr) {
        throw std::invalid_argument("MyString: null pointer");
    }
    return static_cast<int>(std::strlen(str));
}

void MyString::check_index(int index) const {
    if (index < 0 || index >= size_) {
        throw std::out_of_range("MyString: index out of range");
    }
}

void MyString::reallocate(int new_capacity) {
    char* new_data = new char[new_capacity];
    if (data_ != nullptr) {
        std::memcpy(new_data, data_, size_ + 1);
    } else {
        new_data[0] = '\0';
    }
    delete[] data_;
    data_ = new_data;
    capacity_ = new_capacity;
}

void MyString::ensure_capacity(int new_size) {
    int required_capacity = new_size + 1;
    if (required_capacity > capacity_) {
        reallocate(required_capacity);
    }
}

char* MyString::make_gap(int index, int count, int length) {
    if (index < 0 || index > size_) {
        throw std::out_of_range("MyString: index out of range");
    }
    if (count < 0 || length < 0) {
        throw std::invalid_argument("MyString: negative count");
    }
    if (count > size_ - index) {
        count = size_ - index;
    }
    if (count == 0 && length == 0) {
        return nullptr;
    }

    int new_size = size_ - count + length;
    ensure_capacity(new_size);

    int tail_length = size_ - index - count;
    std::memmove(data_ + index + length, data_ + index + count, tail_length + 1);
    size_ = new_size;
    return data_ + index;
}

void MyString::replace_impl(int index, int count, const char* source, int source_length) {
    // The source may point into our own buffer (e.g. str.append(str)),
    // and make_gap can reallocate or shift it, so copy it first.
    bool source_is_inside = data_ != nullptr && source >= data_ && source < data_ + capacity_;
    if (source_is_inside) {
        MyString source_copy(source, source_length);
        replace_impl(index, count, source_copy.c_str(), source_copy.size());
        return;
    }
    char* gap = make_gap(index, count, source_length);
    if (source_length > 0) {
        std::memcpy(gap, source, source_length);
    }
}

void MyString::replace_part(int index, int count, const char* source, int source_length,
                            int source_index, int source_count) {
    if (source_index < 0 || source_index > source_length) {
        throw std::out_of_range("MyString: source index out of range");
    }
    if (source_count < 0) {
        throw std::invalid_argument("MyString: negative count");
    }
    int available = source_length - source_index;
    if (source_count > available) {
        source_count = available;
    }
    replace_impl(index, count, source + source_index, source_count);
}

void MyString::replace_fill(int index, int count, int fill_count, char ch) {
    char* gap = make_gap(index, count, fill_count);
    if (fill_count > 0) {
        std::memset(gap, ch, fill_count);
    }
}

int MyString::find_impl(const char* str, int length, int index) const {
    if (index < 0) {
        throw std::out_of_range("MyString: index out of range");
    }
    const char* text = c_str();
    for (int i = index; i + length <= size_; ++i) {
        if (std::memcmp(text + i, str, length) == 0) {
            return i;
        }
    }
    return cNotFound;
}

// ---------- Stream I/O ----------

std::ostream& operator<<(std::ostream& stream, const MyString& str) {
    return stream << std::string(str.c_str(), str.size());
}

// ДОП Файловый ввод и вывод через operator>> и operator<<
std::ofstream& operator<<(std::ofstream& stream, const MyString& str) {
    static_cast<std::ostream&>(stream) << str;
    return stream;
}

std::ifstream& operator>>(std::ifstream& stream, MyString& str) {
    std::string line;
    if (std::getline(stream, line)) {
        // The buffer capacity is an int and includes the terminating null.
        constexpr std::size_t max_length = std::numeric_limits<int>::max() - 1;
        if (line.size() > max_length) {
            stream.setstate(std::ios::failbit);
        } else {
            str = line;
        }
    }
    return stream;
}
// КОНЕЦ ДОП

// ДОП FormatDouble() и CheckConversionEnd() — вспомогательные методы преобразования
std::string MyString::FormatDouble(double value) {
    std::ostringstream oss;
    oss.precision(std::numeric_limits<double>::max_digits10);
    oss << value;
    return oss.str();
}

void MyString::CheckConversionEnd(std::size_t position, std::size_t length, const char* message) {
    if (position != length) {
        throw MyStringConversionError(message);
    }
}
// КОНЕЦ ДОП
