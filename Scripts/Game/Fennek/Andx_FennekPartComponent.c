[ComponentEditorProps(category: "Andx/Fennek", description: "Hides an attached part once its vehicle is destroyed")]
class Andx_FennekPartComponentClass : ScriptComponentClass
{
}

//! The game replaces only the hull by the wreck. The wreck model has its own burnt parts, so the attached ones must vanish.
class Andx_FennekPartComponent : ScriptComponent
{
	protected static const int INTERVAL = 250;
	protected static const float MAX_SPEED = 0.5; // m/s

	protected bool m_bHidden;

	//------------------------------------------------------------------------------------------------
	//! \return true if the vehicle this entity belongs to is a wreck
	static bool IsWreck(notnull IEntity entity)
	{
		SCR_DamageManagerComponent damage = SCR_DamageManagerComponent.Cast(entity.GetRootParent().FindComponent(SCR_DamageManagerComponent));
		return damage && damage.GetState() == EDamageState.DESTROYED;
	}

	//------------------------------------------------------------------------------------------------
	static bool IsStanding(notnull IEntity entity)
	{
		Physics physics = entity.GetPhysics();
		return !physics || physics.GetVelocity().Length() < MAX_SPEED;
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (GetGame().InPlayMode())
			GetGame().GetCallqueue().CallLater(Check, INTERVAL, true, owner);
	}

	//------------------------------------------------------------------------------------------------
	//! Asks regularly instead of waiting for an event, so that players who join later see the same. Repairing shows the part again.
	protected void Check(IEntity owner)
	{
		if (!owner)
			return;

		bool destroyed = IsWreck(owner);
		if (destroyed == m_bHidden)
			return;

		m_bHidden = destroyed;
		if (destroyed)
			owner.ClearFlags(EntityFlags.VISIBLE | EntityFlags.TRACEABLE, true);
		else
			owner.SetFlags(EntityFlags.VISIBLE | EntityFlags.TRACEABLE, true);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Check);

		super.OnDelete(owner);
	}
}
