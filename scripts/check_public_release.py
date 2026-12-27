from check_retail_release import validate
import sys
if __name__ == '__main__':
    validate('--execute' in sys.argv)
    from check_course_bridges import check
    check('--execute' in sys.argv)
    from check_math_titles import check as check_math_titles
    check_math_titles()
    from check_learning_materials import check as check_learning_materials
    check_learning_materials('--execute' in sys.argv)
    from check_visual_cases import check as check_visual_cases, page
    check_visual_cases()
    from check_diagram_practice import check as check_diagram_practice
    check_diagram_practice(reader=page)
