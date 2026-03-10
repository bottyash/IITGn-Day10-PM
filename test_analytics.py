"""
Day-10 PM  —  test_analytics.py
Assert-based tests for student_analytics.py
Minimum 3 tests per function (15 functions tested across 5 analytics functions)
Run: python test_analytics.py
"""

from student_analytics import (
    create_student,
    calculate_gpa,
    get_top_performers,
    generate_report,
    classify_students,
    SAMPLE_STUDENTS,
)


# ══════════════════════════════════════════════════════
# Tests for create_student
# ══════════════════════════════════════════════════════

def test_create_student_basic():
    s = create_student("Alice", "R001", math=80, python=90)
    assert s["name"] == "Alice"
    assert s["roll"] == "R001"
    assert s["marks"] == {"math": 80, "python": 90}
    assert s["attendance"] == 100.0
    print("PASS test_create_student_basic")

def test_create_student_no_marks():
    s = create_student("Bob", "R002")
    assert s["marks"] == {}
    print("PASS test_create_student_no_marks")

def test_create_student_strips_whitespace():
    s = create_student("  Carol  ", " R003 ")
    assert s["name"] == "Carol"
    assert s["roll"] == "R003"
    print("PASS test_create_student_strips_whitespace")

def test_create_student_raises_on_empty_name():
    try:
        create_student("", "R004", math=70)
        assert False, "Expected ValueError"
    except ValueError:
        pass
    print("PASS test_create_student_raises_on_empty_name")

def test_create_student_raises_on_invalid_mark():
    try:
        create_student("Dave", "R005", math=150)
        assert False, "Expected ValueError"
    except ValueError:
        pass
    print("PASS test_create_student_raises_on_invalid_mark")


# ══════════════════════════════════════════════════════
# Tests for calculate_gpa
# ══════════════════════════════════════════════════════

def test_calculate_gpa_basic():
    result = calculate_gpa(85, 92, 78)
    assert result == 8.5, f"Expected 8.5, got {result}"
    print("PASS test_calculate_gpa_basic")

def test_calculate_gpa_empty():
    assert calculate_gpa() == 0.0
    print("PASS test_calculate_gpa_empty")

def test_calculate_gpa_custom_scale():
    result = calculate_gpa(80, scale=4.0)
    assert result == 3.2, f"Expected 3.2, got {result}"
    print("PASS test_calculate_gpa_custom_scale")

def test_calculate_gpa_perfect_score():
    assert calculate_gpa(100, 100, scale=10.0) == 10.0
    print("PASS test_calculate_gpa_perfect_score")

def test_calculate_gpa_raises_on_invalid_scale():
    try:
        calculate_gpa(85, scale=0)
        assert False, "Expected ValueError"
    except ValueError:
        pass
    print("PASS test_calculate_gpa_raises_on_invalid_scale")


# ══════════════════════════════════════════════════════
# Tests for get_top_performers
# ══════════════════════════════════════════════════════

def test_get_top_performers_overall():
    top = get_top_performers(SAMPLE_STUDENTS, n=1)
    assert top[0]["name"] == "Priya", f"Expected Priya, got {top[0]['name']}"
    print("PASS test_get_top_performers_overall")

def test_get_top_performers_by_subject():
    top = get_top_performers(SAMPLE_STUDENTS, n=1, subject="python")
    assert top[0]["name"] == "Meera", f"Expected Meera, got {top[0]['name']}"
    print("PASS test_get_top_performers_by_subject")

def test_get_top_performers_empty_input():
    assert get_top_performers([], n=5) == []
    print("PASS test_get_top_performers_empty_input")

def test_get_top_performers_n_larger_than_list():
    top = get_top_performers(SAMPLE_STUDENTS, n=100)
    assert len(top) == len(SAMPLE_STUDENTS)
    print("PASS test_get_top_performers_n_larger_than_list")

def test_get_top_performers_case_insensitive_subject():
    top1 = get_top_performers(SAMPLE_STUDENTS, n=3, subject="python")
    top2 = get_top_performers(SAMPLE_STUDENTS, n=3, subject="PYTHON")
    assert [s["name"] for s in top1] == [s["name"] for s in top2]
    print("PASS test_get_top_performers_case_insensitive_subject")


# ══════════════════════════════════════════════════════
# Tests for generate_report
# ══════════════════════════════════════════════════════

def test_generate_report_contains_name():
    report = generate_report(SAMPLE_STUDENTS[0])
    assert "Amit" in report
    print("PASS test_generate_report_contains_name")

def test_generate_report_empty_student():
    report = generate_report({})
    assert report == "No data."
    print("PASS test_generate_report_empty_student")

def test_generate_report_verbose_includes_subjects():
    report = generate_report(SAMPLE_STUDENTS[0], verbose=True)
    assert "math" in report.lower() or "Math" in report
    print("PASS test_generate_report_verbose_includes_subjects")

def test_generate_report_grade_a_student():
    report = generate_report(SAMPLE_STUDENTS[1], include_grade=True)  # Priya avg ~91
    assert "A" in report
    print("PASS test_generate_report_grade_a_student")


# ══════════════════════════════════════════════════════
# Tests for classify_students
# ══════════════════════════════════════════════════════

def test_classify_students_all_bands_present():
    result = classify_students(SAMPLE_STUDENTS)
    for band in ("A", "B", "C", "D"):
        assert band in result, f"Missing band {band}"
    print("PASS test_classify_students_all_bands_present")

def test_classify_students_correct_band():
    result = classify_students(SAMPLE_STUDENTS)
    a_names = [s["name"] for s in result["A"]]
    # Priya avg ~91.3, Meera avg ~89  → both Grade A
    assert "Priya" in a_names, f"Priya should be in A, got A={a_names}"
    assert "Meera" in a_names
    print("PASS test_classify_students_correct_band")

def test_classify_students_empty_input():
    result = classify_students([])
    for band in ("A", "B", "C", "D"):
        assert result[band] == []
    print("PASS test_classify_students_empty_input")

def test_classify_students_karan_in_d():
    result = classify_students(SAMPLE_STUDENTS)
    d_names = [s["name"] for s in result["D"]]
    # Karan avg = (45+50+48)/3 = 47.67  → Grade D
    assert "Karan" in d_names, f"Karan should be in D, got D={d_names}"
    print("PASS test_classify_students_karan_in_d")


# ══════════════════════════════════════════════════════
# Run all tests
# ══════════════════════════════════════════════════════

if __name__ == "__main__":
    tests = [
        test_create_student_basic,
        test_create_student_no_marks,
        test_create_student_strips_whitespace,
        test_create_student_raises_on_empty_name,
        test_create_student_raises_on_invalid_mark,
        test_calculate_gpa_basic,
        test_calculate_gpa_empty,
        test_calculate_gpa_custom_scale,
        test_calculate_gpa_perfect_score,
        test_calculate_gpa_raises_on_invalid_scale,
        test_get_top_performers_overall,
        test_get_top_performers_by_subject,
        test_get_top_performers_empty_input,
        test_get_top_performers_n_larger_than_list,
        test_get_top_performers_case_insensitive_subject,
        test_generate_report_contains_name,
        test_generate_report_empty_student,
        test_generate_report_verbose_includes_subjects,
        test_generate_report_grade_a_student,
        test_classify_students_all_bands_present,
        test_classify_students_correct_band,
        test_classify_students_empty_input,
        test_classify_students_karan_in_d,
    ]

    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"FAIL {test.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"ERROR {test.__name__}: {e}")
            failed += 1

    print(f"\n{'='*40}")
    print(f"  Results: {passed} passed, {failed} failed  ({len(tests)} total)")
    print("="*40)
