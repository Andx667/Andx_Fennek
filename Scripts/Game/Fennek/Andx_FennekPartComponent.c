[ComponentEditorProps(category: "Andx/Fennek", description: "Hides an attached part once its vehicle is destroyed")]
class Andx_FennekPartComponentClass : ScriptComponentClass
{
}

//! The game replaces only the hull by the wreck. The wreck model has its own burnt parts, so the attached ones must vanish.
class Andx_FennekPartComponent : ScriptComponent
{
	protected static const int INTERVAL = 250;

	protected bool m_bHidden;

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

		SCR_DamageManagerComponent damage = SCR_DamageManagerComponent.Cast(owner.GetRootParent().FindComponent(SCR_DamageManagerComponent));
		bool destroyed = damage && damage.GetState() == EDamageState.DESTROYED;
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
