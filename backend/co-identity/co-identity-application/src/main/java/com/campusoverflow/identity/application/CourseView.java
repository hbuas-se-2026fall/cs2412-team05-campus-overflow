package com.campusoverflow.identity.application;

/**
 * 课程视图。myRole 仅在成员状态为 APPROVED 时有值（取 CourseRole 名），否则为 null；
 * myStatus 返回 CourseMemberStatus 名（PENDING / APPROVED / REJECTED），非成员为 null，
 * 供前端区分「待审核」与「已拒绝」，避免刷新后重复提交选课申请。
 */
public record CourseView(long id, String code, String name, String term, long teacherId, String teacherName,
                         String myRole, String myStatus) {
}
